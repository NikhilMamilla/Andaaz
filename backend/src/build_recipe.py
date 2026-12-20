"""Step Functions task: Transcribe output + video frames -> structured recipe via Amazon Bedrock (Converse, forced tool use)."""
import json
import os
import re

import boto3
from botocore.config import Config

from common import BUCKET, list_frame_keys, nearest, s3

MODEL_ID = os.environ.get("MODEL_ID", "global.amazon.nova-2-lite-v1:0")
bedrock = boto3.client(
    "bedrock-runtime",
    region_name=os.environ.get("BEDROCK_REGION") or os.environ.get("AWS_REGION"),
    config=Config(read_timeout=180, retries={"max_attempts": 4, "mode": "standard"}),
)

MAX_IMAGES = 20
UNITS = ["g", "ml", "tsp", "tbsp", "cup", "pinch", "piece", "count"]
LANG_NAME = {"te-IN": "Telugu", "hi-IN": "Hindi", "ta-IN": "Tamil", "en-IN": "English (Indian)"}


class RecipeQualityError(Exception):
    """Name is matched by the API to show a friendly message."""


SYSTEM_PROMPT = """You are Andaaz, a careful recipe writer for Indian family cooking.
You receive (1) a timestamped transcript of an elder cooking a dish while talking, in {language}, and (2) video frames, each labelled with its time in seconds.
Write down the recipe exactly as this cook makes it, by calling the save_recipe tool once.

Rules, all mandatory:
1. Never invent precision. If the cook gives a vague measure ("thoda sa", "konchem", "oka ginne", "chutki", "andaaz se", "a fistful"), put their exact words in vaguePhrase (in their own script) and estimate a RANGE (low < high) using what is visible in the frames: vessel sizes (katori ~150 ml, steel tumbler ~250 ml, ladle ~60 ml, spoon ~1 tsp to 1 tbsp), hand size, pile size. Set source="estimated", needsCalibration=true, and confidence low or medium.
2. If the cook states an exact amount ("2 cups", "half kilo", "4 cardamom"), use low=high, source="stated", omit vaguePhrase, needsCalibration=false.
3. Every ingredient has t = the transcript time (seconds) where it is mentioned or first used. Every step has tStart and tEnd taken from the transcript times. Only use times that appear in the transcript.
4. originalQuote is the cook's words copied from the transcript, in their language and script. Never translate it.
5. name and step text are clear English for a beginner. localName is the ingredient name in {language} script (for English, repeat the common Indian name).
6. Capture sensory cues the cook relies on ("until it smells nutty", "soft ball in water", "oil separates") in sensoryCue. These are the most valuable part; do not drop them.
7. Steps are in cooking order, one action each, 4 to 12 steps. Include heat (low/medium/high/off) and durationMin when they can be inferred, else omit them.
8. ingredientKey is a short lowercase English key like jaggery, rice_flour, salt, ghee. Use the same key for the same ingredient.
9. Include ingredients you can SEE being added in the frames even if not named aloud; give them confidence low and omit originalQuote if no words exist.
10. Speech recognition of {language} kitchen audio is imperfect. Use the frames and cooking knowledge to correct obvious mis-hearings, but do not add ingredients or steps the cook did not use.
11. season: the Indian festival or season this dish is tied to (Sankranti, Pongal, Lohri, Diwali, Christmas, Winter...); omit if none. tips: 1 to 4 short tips or warnings the cook gives, in English.
"""

RECIPE_SCHEMA = {
    "type": "object",
    "required": ["title", "titleLocal", "servings", "totalTimeMin", "ingredients", "steps", "tips"],
    "properties": {
        "title": {"type": "string", "description": "Dish name in English letters, e.g. Ariselu"},
        "titleLocal": {"type": "string", "description": "Dish name in the cook's script"},
        "season": {"type": "string", "description": "festival or season, omit if none"},
        "servings": {"type": "integer"},
        "totalTimeMin": {"type": "integer"},
        "ingredients": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["ingredientKey", "name", "localName", "quantity", "confidence", "needsCalibration", "t"],
                "properties": {
                    "ingredientKey": {"type": "string"},
                    "name": {"type": "string"},
                    "localName": {"type": "string"},
                    "vaguePhrase": {"type": "string", "description": "cook's exact vague words in their script; omit if amount was stated"},
                    "originalQuote": {"type": "string"},
                    "quantity": {
                        "type": "object",
                        "required": ["low", "high", "unit", "source"],
                        "properties": {
                            "low": {"type": "number"},
                            "high": {"type": "number"},
                            "unit": {"type": "string", "enum": UNITS},
                            "source": {"type": "string", "enum": ["estimated", "stated"]},
                        },
                    },
                    "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                    "needsCalibration": {"type": "boolean"},
                    "t": {"type": "number", "description": "seconds; a time from the transcript"},
                },
            },
        },
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["text", "tStart", "tEnd"],
                "properties": {
                    "text": {"type": "string"},
                    "originalQuote": {"type": "string"},
                    "tStart": {"type": "number"},
                    "tEnd": {"type": "number"},
                    "sensoryCue": {"type": "string"},
                    "durationMin": {"type": "number"},
                    "heat": {"type": "string", "enum": ["low", "medium", "high", "off"]},
                },
            },
        },
        "tips": {"type": "array", "items": {"type": "string"}},
    },
}


# ---------- transcript ----------

def segments_from_transcribe(doc, max_len=12.0, gap=1.2):
    """Group Transcribe word items into short timestamped segments: [{t, end, text}]."""
    segs, cur = [], None
    for item in doc["results"]["items"]:
        word = item["alternatives"][0]["content"]
        if item["type"] == "punctuation":
            if cur:
                cur["text"] += word
                if word in ".?!।" and cur["end"] - cur["t"] > 3:
                    segs.append(cur)
                    cur = None
            continue
        start, end = float(item["start_time"]), float(item["end_time"])
        if cur and (start - cur["end"] > gap or end - cur["t"] > max_len):
            segs.append(cur)
            cur = None
        if not cur:
            cur = {"t": round(start, 1), "end": end, "text": word}
        else:
            cur["text"] += " " + word
            cur["end"] = end
    if cur:
        segs.append(cur)
    return segs


def snap(t, starts):
    """Snap a model-cited time to the nearest real transcript timestamp."""
    if not starts:
        return 0.0
    try:
        t = float(t)
    except (TypeError, ValueError):
        return starts[0]
    return min(starts, key=lambda s: abs(s - t))


# ---------- validation ----------

def display(q):
    lo, hi, unit = q["low"], q["high"], q["unit"]
    fmt = lambda v: f"{v:g}"
    if lo == hi:
        return f"{fmt(lo)} {unit}"
    return f"about {fmt(lo)}-{fmt(hi)} {unit}"


def validate(draft, starts, duration):
    """Return (clean_recipe_fields, errors). Fixes what is safe to fix, reports what the model must redo."""
    errors = []
    ings, steps = draft.get("ingredients") or [], draft.get("steps") or []
    if len(ings) < 2:
        errors.append("fewer than 2 ingredients; list every ingredient the cook uses")
    if len(steps) < 2:
        errors.append("fewer than 2 steps; list every step in order")
    if not str(draft.get("title") or "").strip():
        errors.append("title is missing")
    for i, ing in enumerate(ings):
        if not str(ing.get("name") or "").strip():
            errors.append(f"ingredient {i} has no name")
        q = ing.get("quantity") or {}
        if q.get("unit") not in UNITS:
            errors.append(f"ingredient {i} ({ing.get('name')}): unit must be one of {UNITS}")
            continue
        try:
            q["low"], q["high"] = float(q["low"]), float(q["high"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"ingredient {i} ({ing.get('name')}): low and high must be numbers")
            continue
        if q["low"] > q["high"]:
            q["low"], q["high"] = q["high"], q["low"]
        if q["low"] <= 0:
            errors.append(f"ingredient {i} ({ing.get('name')}): quantity must be positive")
        vague = bool(ing.get("vaguePhrase"))
        q["source"] = "estimated" if vague or q["low"] != q["high"] else q.get("source", "stated")
        ing["needsCalibration"] = vague
        if vague and ing.get("confidence") == "high":
            ing["confidence"] = "medium"
        q["display"] = display(q)
        ing["ingredientKey"] = re.sub(r"[^a-z0-9]+", "_", str(ing.get("ingredientKey", "")).lower()).strip("_") or f"item{i}"
        ing["t"] = snap(ing.get("t"), starts)
    for i, s in enumerate(steps):
        if not str(s.get("text") or "").strip():
            errors.append(f"step {i} has no text")
        s["tStart"] = snap(s.get("tStart"), starts)
        try:
            t_end = float(s.get("tEnd") or s["tStart"])
        except (TypeError, ValueError):
            t_end = s["tStart"]
        s["tEnd"] = max(s["tStart"], min(t_end, duration or t_end))
    return draft, errors


# ---------- Bedrock ----------

def build_messages(segs, frame_keys, job):
    lines = "\n".join(f"[{s['t']:.1f}s] {s['text']}" for s in segs) or "(no speech detected)"
    hint = f"\nThe family says this dish is: {job['dishHint']}." if job.get("dishHint") else ""
    content = [{"text": f"Cook: {job['cookName']}. Language: {LANG_NAME[job['language']]}.{hint}\n\nTRANSCRIPT\n{lines}\n\nFRAMES follow, each labelled with its time."}]
    step = max(1, -(-len(frame_keys) // MAX_IMAGES))
    for key in frame_keys[::step][:MAX_IMAGES]:
        jpeg = s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()
        content.append({"text": f"Frame at {float(key.rsplit('/', 1)[1][:-4]):.1f}s"})
        content.append({"image": {"format": "jpeg", "source": {"bytes": jpeg}}})
    content.append({"text": "Now call save_recipe with the complete recipe."})
    return [{"role": "user", "content": content}]


def call_model(system, messages):
    resp = bedrock.converse(
        modelId=MODEL_ID,
        system=[{"text": system}],
        messages=messages,
        toolConfig={
            "tools": [{"toolSpec": {"name": "save_recipe", "description": "Save the structured recipe.",
                                    "inputSchema": {"json": RECIPE_SCHEMA}}}],
            "toolChoice": {"any": {}},
        },
        inferenceConfig={"maxTokens": 6000, "temperature": 0},
    )
    content = resp["output"]["message"]["content"]
    for block in content:
        if "toolUse" in block:
            return resp["output"]["message"], block["toolUse"]
    return resp["output"]["message"], None


def generate(segs, frame_keys, job):
    system = SYSTEM_PROMPT.format(language=LANG_NAME[job["language"]])
    messages = build_messages(segs, frame_keys, job)
    starts = [s["t"] for s in segs]
    duration = float(job.get("durationSec") or (segs[-1]["end"] if segs else 0))
    errors = ["no tool call"]
    for attempt in range(2):
        message, tool = call_model(system, messages)
        if tool is None:
            messages += [message, {"role": "user", "content": [{"text": "Call the save_recipe tool now."}]}]
            continue
        draft, errors = validate(tool["input"], starts, duration)
        if not errors:
            return draft
        print(f"attempt {attempt} validation errors: {errors}")
        messages += [message, {"role": "user", "content": [{"toolResult": {
            "toolUseId": tool["toolUseId"], "status": "error",
            "content": [{"text": "Fix these problems and call save_recipe again: " + "; ".join(errors)}]}}]}]
    raise RecipeQualityError("; ".join(errors))


def handler(event, context):
    job_id = event["jobId"]
    doc = json.loads(s3.get_object(Bucket=BUCKET, Key=f"transcripts/{job_id}.json")["Body"].read())
    segs = segments_from_transcribe(doc)
    frame_keys = list_frame_keys(job_id)
    if not segs and not frame_keys:
        raise RecipeQualityError("no speech and no frames")
    draft = generate(segs, frame_keys, event)

    ingredients, seen = [], {}
    for ing in draft["ingredients"]:
        key = ing["ingredientKey"]
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key = f"{key}_{seen[key]}"
        ingredients.append({
            "ingredientKey": key, "name": ing["name"], "localName": ing.get("localName"),
            "vaguePhrase": ing.get("vaguePhrase") or None, "originalQuote": ing.get("originalQuote"),
            "quantity": ing["quantity"], "confidence": ing.get("confidence", "medium"),
            "needsCalibration": ing["needsCalibration"],
            "evidence": {"t": ing["t"], "frameKey": nearest(frame_keys, ing["t"])},
        })
    steps = []
    for n, s in enumerate(draft["steps"], 1):
        steps.append({
            "n": n, "text": s["text"], "originalQuote": s.get("originalQuote"), "tStart": s["tStart"], "tEnd": s["tEnd"],
            "frameKey": nearest(frame_keys, (s["tStart"] + s["tEnd"]) / 2), "sensoryCue": s.get("sensoryCue"),
            "durationMin": s.get("durationMin"), "heat": s.get("heat"),
        })
    return {
        "jobId": job_id, "title": draft["title"], "titleLocal": draft.get("titleLocal"), "language": event["language"],
        "season": draft.get("season"), "cook": {"cookId": event["cookId"], "name": event["cookName"]},
        "servings": draft["servings"] if isinstance(draft.get("servings"), int) and draft["servings"] > 0 else 4,
        "totalTimeMin": draft.get("totalTimeMin"),
        "video": {"key": event["videoKey"], "durationSec": float(event.get("durationSec") or 0)},
        "ingredients": ingredients, "steps": steps, "tips": draft.get("tips") or [],
        "transcript": [{"t": s["t"], "text": s["text"]} for s in segs],
    }
