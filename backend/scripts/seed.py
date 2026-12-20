"""Insert finished recipes into the deployed table so the family book is never empty.

Usage (from repo root, AWS credentials set):
  python backend/scripts/seed.py contracts/sample-recipe.json --family reddy-family
Each JSON file is a Recipe object (contracts/SPEC.md). Its cook is (re)created with the same deterministic
cookId the API uses, so calibrations made in the app apply to seeded recipes too.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))


def stack_output(stack, key, region):
    return subprocess.check_output(
        [os.environ.get("AWS_CLI", "aws"), "cloudformation", "describe-stacks", "--stack-name", stack, "--region", region, "--query",
         f"Stacks[0].Outputs[?OutputKey=='{key}'].OutputValue", "--output", "text"], text=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--family", default="reddy-family")
    ap.add_argument("--stack", default="andaaz")
    ap.add_argument("--region", default="ap-south-1")
    args = ap.parse_args()
    os.environ["AWS_REGION"] = os.environ["AWS_DEFAULT_REGION"] = args.region
    os.environ["TABLE_NAME"] = stack_output(args.stack, "TableName", args.region)
    os.environ["MEDIA_BUCKET"] = stack_output(args.stack, "MediaBucketName", args.region)

    from api import cook_id_for, slug
    from common import table
    from save_recipe import save

    family = slug(args.family)
    for f in args.files:
        recipe = json.loads(Path(f).read_text(encoding="utf-8"))
        name = recipe["cook"]["name"]
        cook_id = cook_id_for(family, name)
        recipe["cook"] = {"cookId": cook_id, "name": name}
        table.put_item(Item={"pk": f"COOK#{cook_id}", "sk": "META", "cookId": cook_id, "name": name, "familyCode": family})
        for k in ("recipeId", "createdAt"):
            recipe.pop(k, None)
        rid = save(recipe, family)
        print(f"seeded {recipe['title']} -> {rid} (cook {cook_id}, family {family})")


if __name__ == "__main__":
    main()
