"""Snapshot a finished recipe (as stored, with S3 keys) plus its frames and video into demo/seed/<name>/.

Usage: python backend/scripts/export_run.py <recipeId> <name> [--stack andaaz] [--region ap-south-1]
This is the demo's fallback: seed.py can restore the snapshot into any stack, so the demo never depends on a live run.
Videos are gitignored (*.mp4); frames and recipe.json are committed.
"""
import argparse
import json
from pathlib import Path

import boto3

ROOT = Path(__file__).parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe_id")
    ap.add_argument("name")
    ap.add_argument("--stack", default="andaaz")
    ap.add_argument("--region", default="ap-south-1")
    args = ap.parse_args()
    outputs = boto3.client("cloudformation", region_name=args.region).describe_stacks(StackName=args.stack)["Stacks"][0]["Outputs"]
    out = {o["OutputKey"]: o["OutputValue"] for o in outputs}
    table = boto3.resource("dynamodb", region_name=args.region).Table(out["TableName"])
    s3 = boto3.client("s3", region_name=args.region)
    bucket = out["MediaBucketName"]

    item = table.get_item(Key={"pk": f"RECIPE#{args.recipe_id}", "sk": "META"})["Item"]
    recipe = json.loads(item["body"])
    dest = ROOT / "demo" / "seed" / args.name
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "recipe.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=1), encoding="utf-8")

    keys = {recipe["video"].get("key")}
    keys |= {i["evidence"].get("frameKey") for i in recipe["ingredients"]}
    keys |= {s.get("frameKey") for s in recipe["steps"]}
    keys.discard(None)
    for key in sorted(keys):
        target = dest / "media" / key
        target.parent.mkdir(parents=True, exist_ok=True)
        s3.download_file(bucket, key, str(target))
    print(f"exported {recipe['title']} with {len(keys)} media files to {dest}")


if __name__ == "__main__":
    main()
