"""Run the production prompt + tool schema against Bedrock on the sample transcript (no S3, no deploy needed).

Usage: python backend/scripts/smoke_bedrock.py --model apac.amazon.nova-pro-v1:0 --region ap-south-1 [--image frame.jpg]
Prints the validated recipe, or the validation errors.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "backend" / "src"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--region", default="ap-south-1")
    ap.add_argument("--image", help="optional JPEG to send as a frame at t=34s")
    args = ap.parse_args()
    os.environ.update(MODEL_ID=args.model, BEDROCK_REGION=args.region, AWS_REGION=args.region, AWS_DEFAULT_REGION=args.region)

    import build_recipe as br

    sample = json.loads((ROOT / "contracts" / "sample-recipe.json").read_text(encoding="utf-8"))
    segs = [{"t": s["t"], "end": s["t"] + 5, "text": s["text"]} for s in sample["transcript"]]
    job = {"cookName": "Ammamma", "language": "te-IN", "dishHint": "Sankranti ariselu", "durationSec": 142}
    messages = br.build_messages(segs, [], job)
    if args.image:
        img = {"image": {"format": "jpeg", "source": {"bytes": Path(args.image).read_bytes()}}}
        messages[0]["content"][-1:-1] = [{"text": "Frame at 34.0s"}, img]
    system = br.SYSTEM_PROMPT.format(language="Telugu")
    start = time.time()
    message, tool = br.call_model(system, messages)
    print(f"model={args.model} seconds={time.time() - start:.1f}")
    if tool is None:
        print("NO TOOL CALL:", json.dumps(message, ensure_ascii=False)[:2000])
        sys.exit(1)
    draft, errors = br.validate(tool["input"], [s["t"] for s in segs], 142)
    print(json.dumps(draft, ensure_ascii=False, indent=1))
    print("ERRORS:", errors or "none")


if __name__ == "__main__":
    main()
