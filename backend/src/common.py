"""Shared AWS clients and helpers for every Andaaz Lambda."""
import json
import os
from datetime import datetime, timezone

import boto3
from botocore.config import Config

REGION = os.environ.get("AWS_REGION", "ap-south-1")
TABLE_NAME = os.environ.get("TABLE_NAME", "andaaz")
BUCKET = os.environ.get("MEDIA_BUCKET", "")

table = boto3.resource("dynamodb").Table(TABLE_NAME)
# Regional endpoint + SigV4: the global endpoint 307-redirects outside us-east-1, which breaks browser PUTs.
s3 = boto3.client(
    "s3",
    region_name=REGION,
    endpoint_url=f"https://s3.{REGION}.amazonaws.com",
    config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}),
)

URL_TTL = 6 * 3600


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def presign_get(key):
    if not key:
        return None
    return s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=URL_TTL)


def frame_key(job_id, t):
    return f"frames/{job_id}/{float(t):08.1f}.jpg"


def frame_time(key):
    return float(key.rsplit("/", 1)[1][:-4])


def list_frame_keys(job_id):
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix=f"frames/{job_id}/")
    return sorted((o["Key"] for o in resp.get("Contents", [])), key=frame_time)


def nearest(keys, t):
    if not keys or t is None:
        return None
    return min(keys, key=lambda k: abs(frame_time(k) - float(t)))


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, default=str)
