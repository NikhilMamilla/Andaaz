"""HTTP API: every route in contracts/SPEC.md, dispatched on the HTTP API routeKey."""
import base64
import hashlib
import json
import os
import re
import secrets

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from calibration import apply_calibrations, cal_id
from common import BUCKET, dumps, frame_key, list_frame_keys, now_iso, presign_get, s3, table

sfn = boto3.client("stepfunctions")
STATE_MACHINE_ARN = os.environ.get("STATE_MACHINE_ARN", "")

LANGUAGES = {"te-IN", "hi-IN", "ta-IN", "en-IN"}
UNITS = {"g", "ml", "tsp", "tbsp", "cup", "pinch", "piece", "count"}
MAX_DURATION_SEC = 240
MAX_VIDEO_BYTES = 150 * 1024 * 1024
MAX_FRAMES = 30
VIDEO_EXT = {"video/mp4": "mp4", "video/webm": "webm", "video/quicktime": "mp4", "audio/mpeg": "mp3", "audio/mp4": "m4a"}

# Shown on the "Behind the scenes" panel when a job fails; keyed by the Step Functions error name.
FRIENDLY_ERRORS = {
    "RecipeQualityError": "We could not find a clear recipe in this video. Try a clip where the cook names ingredients out loud.",
    "ServiceNotEnabled": "AWS has not enabled speech or AI for this account yet. This is on our side, not your video; please try again later.",
    "TranscriptionFailed": "Amazon Transcribe could not understand the audio. Check the language and that the cook is audible.",
}


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def bad(msg):
    return ApiError(400, "BAD_REQUEST", msg)


def not_found(what):
    return ApiError(404, "NOT_FOUND", f"{what} not found")


def resp(status, body):
    return {"statusCode": status, "headers": {"Content-Type": "application/json"}, "body": dumps(body)}


def body_of(event):
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise bad("body must be JSON")
    if not isinstance(data, dict):
        raise bad("body must be a JSON object")
    return data


def text_field(data, name, required=True, max_len=80):
    v = data.get(name)
    if v is None or v == "":
        if required:
            raise bad(f"{name} is required")
        return None
    if not isinstance(v, str) or len(v.strip()) == 0 or len(v) > max_len:
        raise bad(f"{name} must be a string of 1-{max_len} characters")
    return v.strip()


def slug(s):
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-") or "family"


def cook_id_for(family_code, cook_name):
    # Same family + same cook name -> same cook, so calibrations carry over without the client tracking ids.
    return "c_" + hashlib.sha1(f"{family_code}|{cook_name.casefold()}".encode()).hexdigest()[:10]


def get_item(pk, sk="META"):
    return table.get_item(Key={"pk": pk, "sk": sk}).get("Item")


def load_job(job_id):
    job = get_item(f"JOB#{job_id}")
    if not job:
        raise not_found("job")
    return job


# ---------- routes ----------

def create_job(event, data):
    family = slug(text_field(data, "familyCode"))
    cook_name = text_field(data, "cookName", max_len=40)
    language = data.get("language")
    if language not in LANGUAGES:
        raise bad(f"language must be one of {sorted(LANGUAGES)}")
    duration = data.get("videoDurationSec")
    if not isinstance(duration, (int, float)) or duration <= 0:
        raise bad("videoDurationSec must be a positive number")
    if duration > MAX_DURATION_SEC:
        raise bad(f"video must be {MAX_DURATION_SEC // 60} minutes or shorter")
    content_type = data.get("contentType") or "video/mp4"
    if content_type not in VIDEO_EXT:
        raise bad(f"contentType must be one of {sorted(VIDEO_EXT)}")
    dish_hint = text_field(data, "dishHint", required=False, max_len=120)

    cook_id = data.get("cookId") or cook_id_for(family, cook_name)
    if not re.fullmatch(r"c_[a-z0-9]{4,20}", str(cook_id)):
        raise bad("cookId is invalid")
    job_id = "j_" + secrets.token_hex(5)
    video_key = f"videos/{job_id}.{VIDEO_EXT[content_type]}"
    created = now_iso()

    table.put_item(Item={"pk": f"COOK#{cook_id}", "sk": "META", "cookId": cook_id, "name": cook_name, "familyCode": family})
    table.put_item(Item={
        "pk": f"JOB#{job_id}", "sk": "META", "jobId": job_id, "status": "QUEUED",
        "stageLabel": "Waiting for the video upload", "service": "Amazon S3", "progressPct": 5,
        "events": [{"ts": created, "state": "CreateJob", "service": "Amazon API Gateway + AWS Lambda"}],
        "familyCode": family, "cookId": cook_id, "cookName": cook_name, "language": language,
        "dishHint": dish_hint or "", "durationSec": str(duration), "videoKey": video_key, "createdAt": created,
    })
    url = s3.generate_presigned_url(
        "put_object", Params={"Bucket": BUCKET, "Key": video_key, "ContentType": content_type}, ExpiresIn=3600
    )
    return resp(201, {"jobId": job_id, "cookId": cook_id,
                      "upload": {"url": url, "method": "PUT", "headers": {"Content-Type": content_type}}})


def put_frames(event, data, job_id):
    load_job(job_id)
    frames = data.get("frames")
    if not isinstance(frames, list) or not frames:
        raise bad("frames must be a non-empty list")
    existing = len(list_frame_keys(job_id))
    if existing + len(frames) > MAX_FRAMES:
        raise bad(f"at most {MAX_FRAMES} frames per job")
    for f in frames:
        t = f.get("t") if isinstance(f, dict) else None
        if not isinstance(t, (int, float)) or t < 0 or t > MAX_DURATION_SEC + 5:
            raise bad("each frame needs a numeric t within the video")
        try:
            jpeg = base64.b64decode(f.get("jpegBase64", "").split(",")[-1], validate=True)
        except (ValueError, TypeError):
            raise bad("jpegBase64 is not valid base64")
        if not jpeg.startswith(b"\xff\xd8") or len(jpeg) > 1_000_000:
            raise bad("each frame must be a JPEG under 1 MB")
        s3.put_object(Bucket=BUCKET, Key=frame_key(job_id, t), Body=jpeg, ContentType="image/jpeg")
    return resp(200, {"stored": existing + len(frames)})


def start_job(event, data, job_id):
    job = load_job(job_id)
    if job["status"] != "QUEUED":
        return resp(202, {"status": job["status"]})
    try:
        head = s3.head_object(Bucket=BUCKET, Key=job["videoKey"])
    except ClientError:
        raise bad("upload the video before starting the job")
    if head["ContentLength"] > MAX_VIDEO_BYTES:
        s3.delete_object(Bucket=BUCKET, Key=job["videoKey"])
        raise bad("video must be 150 MB or smaller")
    sfn_input = {k: job[k] for k in ("jobId", "language", "videoKey", "cookId", "cookName", "familyCode", "dishHint", "durationSec")}
    sfn_input.update(bucket=BUCKET, mediaUri=f"s3://{BUCKET}/{job['videoKey']}")
    try:
        sfn.start_execution(stateMachineArn=STATE_MACHINE_ARN, name=job_id, input=json.dumps(sfn_input))
    except sfn.exceptions.ExecutionAlreadyExists:
        pass
    return resp(202, {"status": "TRANSCRIBING"})


def get_job(event, data, job_id):
    job = load_job(job_id)
    out = {k: job.get(k) for k in ("jobId", "status", "stageLabel", "service")}
    out["progressPct"] = int(job.get("progressPct", 0))
    out["events"] = job.get("events", [])
    if job.get("recipeId"):
        out["recipeId"] = job["recipeId"]
    if job["status"] == "FAILED":
        etype = job.get("errorType") or ""
        cause = job.get("errorCause") or ""
        if "subscription" in cause.lower() or "AccessDenied" in etype or "AccessDenied" in cause:
            key = "ServiceNotEnabled"  # account-level block, not the cook's audio
        elif etype.startswith("Transcribe"):
            key = "TranscriptionFailed"
        else:
            key = etype
        out["error"] = FRIENDLY_ERRORS.get(key, "Something went wrong while making the recipe. Please try again.")
    return resp(200, out)


def calibrations_for(cook_id):
    items = table.query(KeyConditionExpression=Key("pk").eq(f"COOK#{cook_id}") & Key("sk").begins_with("CAL#"))["Items"]
    return [{"phrase": i["phrase"], "ingredientKey": i["ingredientKey"],
             "measured": {"value": float(i["value"]), "unit": i["unit"]}, "updatedAt": i["updatedAt"]} for i in items]


def get_recipe(event, data, recipe_id):
    item = get_item(f"RECIPE#{recipe_id}")
    if not item:
        raise not_found("recipe")
    recipe = json.loads(item["body"])
    cook = recipe["cook"]
    apply_calibrations(recipe, calibrations_for(cook["cookId"]), cook["name"])
    # Pipeline recipes store S3 keys; seeded recipes may carry ready URLs, which are kept.
    if "key" in recipe["video"]:
        recipe["video"]["url"] = presign_get(recipe["video"].pop("key"))
    for ing in recipe["ingredients"]:
        if "frameKey" in ing["evidence"]:
            ing["evidence"]["frameUrl"] = presign_get(ing["evidence"].pop("frameKey"))
    for step in recipe["steps"]:
        if "frameKey" in step:
            step["frameUrl"] = presign_get(step.pop("frameKey"))
    return resp(200, recipe)


def list_recipes(event, data, family_code):
    items = table.query(KeyConditionExpression=Key("pk").eq(f"FAMILY#{slug(family_code)}"), ScanIndexForward=False)["Items"]
    return resp(200, {"recipes": [{
        "recipeId": i["recipeId"], "title": i["title"], "titleLocal": i.get("titleLocal"), "cookName": i["cookName"],
        "cookId": i["cookId"], "thumbnailUrl": presign_get(i.get("thumbKey")), "createdAt": i["createdAt"],
        "season": i.get("season"),
    } for i in items]})


def get_calibrations(event, data, cook_id):
    cook = get_item(f"COOK#{cook_id}")
    if not cook:
        raise not_found("cook")
    return resp(200, {"cook": {"cookId": cook_id, "name": cook["name"]}, "calibrations": calibrations_for(cook_id)})


def put_calibration(event, data, cook_id):
    if not get_item(f"COOK#{cook_id}"):
        raise not_found("cook")
    phrase = text_field(data, "phrase", max_len=60)
    ingredient_key = text_field(data, "ingredientKey", max_len=40)
    measured = data.get("measured")
    if not isinstance(measured, dict) or measured.get("unit") not in UNITS:
        raise bad(f"measured.unit must be one of {sorted(UNITS)}")
    value = measured.get("value")
    if not isinstance(value, (int, float)) or not 0 < value <= 100000:
        raise bad("measured.value must be a positive number")
    table.put_item(Item={
        "pk": f"COOK#{cook_id}", "sk": f"CAL#{cal_id(phrase, ingredient_key)}", "phrase": phrase,
        "ingredientKey": ingredient_key, "value": str(value), "unit": measured["unit"], "updatedAt": now_iso(),
    })
    return get_calibrations(event, data, cook_id)


ROUTES = {
    "POST /jobs": (create_job, None),
    "POST /jobs/{jobId}/frames": (put_frames, "jobId"),
    "POST /jobs/{jobId}/start": (start_job, "jobId"),
    "GET /jobs/{jobId}": (get_job, "jobId"),
    "GET /recipes/{recipeId}": (get_recipe, "recipeId"),
    "GET /families/{familyCode}/recipes": (list_recipes, "familyCode"),
    "GET /cooks/{cookId}/calibrations": (get_calibrations, "cookId"),
    "PUT /cooks/{cookId}/calibrations": (put_calibration, "cookId"),
}


def handler(event, context):
    route = ROUTES.get(event.get("routeKey"))
    if not route:
        return resp(404, {"error": "route not found", "code": "NOT_FOUND"})
    fn, param = route
    try:
        data = body_of(event) if event.get("requestContext", {}).get("http", {}).get("method") in ("POST", "PUT") else {}
        args = [(event.get("pathParameters") or {})[param]] if param else []
        return fn(event, data, *args)
    except ApiError as e:
        return resp(e.status, {"error": e.message, "code": e.code})
    except Exception:
        print(f"ERROR route={event.get('routeKey')}")
        import traceback
        traceback.print_exc()
        return resp(500, {"error": "internal error", "code": "INTERNAL"})
