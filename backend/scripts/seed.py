"""Insert finished recipes into a deployed stack so the family book is never empty and the demo never waits on a live run.

Usage (AWS credentials set; AWS_PROFILE is honoured):
  python backend/scripts/seed.py demo/seed/ariselu/recipe.json --family reddy-family
  python backend/scripts/seed.py contracts/sample-recipe.json
A recipe.json exported by export_run.py sits next to a media/ folder (frames, video) that is uploaded to the
stack's media bucket under the same keys. The cook is (re)created with the same deterministic cookId the API
uses, so calibrations made in the app apply to seeded recipes too.
"""
import argparse
import json
import os
import sys
from pathlib import Path

import boto3

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--family", default="reddy-family")
    ap.add_argument("--stack", default="andaaz")
    ap.add_argument("--region", default="ap-south-1")
    args = ap.parse_args()
    outputs = boto3.client("cloudformation", region_name=args.region).describe_stacks(StackName=args.stack)["Stacks"][0]["Outputs"]
    out = {o["OutputKey"]: o["OutputValue"] for o in outputs}
    os.environ.update(AWS_REGION=args.region, AWS_DEFAULT_REGION=args.region,
                      TABLE_NAME=out["TableName"], MEDIA_BUCKET=out["MediaBucketName"])

    from api import cook_id_for, slug
    from common import BUCKET, s3, table
    from save_recipe import save

    family = slug(args.family)
    for f in map(Path, args.files):
        recipe = json.loads(f.read_text(encoding="utf-8"))
        media = f.parent / "media"
        uploaded = 0
        for p in media.rglob("*") if media.is_dir() else []:
            if p.is_file():
                key = p.relative_to(media).as_posix()
                s3.upload_file(str(p), BUCKET, key, ExtraArgs={"ContentType": "image/jpeg" if p.suffix == ".jpg" else "video/mp4"})
                uploaded += 1
        name = recipe["cook"]["name"]
        cook_id = cook_id_for(family, name)
        recipe["cook"] = {"cookId": cook_id, "name": name}
        table.put_item(Item={"pk": f"COOK#{cook_id}", "sk": "META", "cookId": cook_id, "name": name, "familyCode": family})
        for k in ("recipeId", "createdAt"):
            recipe.pop(k, None)
        rid = save(recipe, family)
        print(f"seeded {recipe['title']} -> {rid} (cook {cook_id}, family {family}, {uploaded} media files)")


if __name__ == "__main__":
    main()
