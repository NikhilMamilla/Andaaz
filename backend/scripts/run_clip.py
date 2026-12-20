"""Run a real cooking clip through the deployed pipeline exactly as the browser does, and print the recipe.

Usage: python backend/scripts/run_clip.py <video> --api <ApiBase> --language te-IN --cook Ammamma
       [--family reddy-family] [--dish "Sankranti ariselu"]
Needs: pip install imageio-ffmpeg (bundles ffmpeg). Frames: one every 5 s, max 30, 640 px wide, JPEG q~0.7.
"""
import argparse
import base64
import json
import re
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CONTENT_TYPES = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".m4a": "audio/mp4", ".mp3": "audio/mpeg"}


def duration_sec(video):
    err = subprocess.run([FFMPEG, "-i", str(video)], capture_output=True, text=True, errors="replace").stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def frames(video, every=5.0, limit=30):
    out = Path(tempfile.mkdtemp())
    subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(video), "-vf", f"fps=1/{every},scale=640:-2",
                    "-q:v", "5", "-frames:v", str(limit), str(out / "f%03d.jpg")], check=True)
    # fps filter emits the first frame at t=0, then every `every` seconds
    return [{"t": i * every, "jpegBase64": base64.b64encode(p.read_bytes()).decode()}
            for i, p in enumerate(sorted(out.glob("f*.jpg")))]


def call(method, url, body=None, headers=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, method=method,
                                 headers=headers or ({"content-type": "application/json"} if body is not None else {}))
    with urllib.request.urlopen(req, timeout=300) as r:
        text = r.read().decode()
        return json.loads(text) if text else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--api", required=True)
    ap.add_argument("--language", default="te-IN")
    ap.add_argument("--cook", default="Ammamma")
    ap.add_argument("--family", default="reddy-family")
    ap.add_argument("--dish")
    args = ap.parse_args()
    video, api = Path(args.video), args.api.rstrip("/")
    ctype = CONTENT_TYPES[video.suffix.lower()]
    dur = duration_sec(video)
    t0 = time.time()
    job = call("POST", f"{api}/jobs", {"familyCode": args.family, "cookName": args.cook, "language": args.language,
                                        "dishHint": args.dish, "videoDurationSec": round(dur, 1), "contentType": ctype})
    jid = job["jobId"]
    print(f"job {jid} cook {job['cookId']} duration {dur:.0f}s")
    call("PUT", job["upload"]["url"], raw=video.read_bytes(), headers=job["upload"]["headers"])
    fr = frames(video)
    for i in range(0, len(fr), 10):  # batches keep each request well under the API payload limit
        stored = call("POST", f"{api}/jobs/{jid}/frames", {"frames": fr[i:i + 10]})["stored"]
    print(f"uploaded video + {stored} frames in {time.time() - t0:.0f}s")
    call("POST", f"{api}/jobs/{jid}/start")
    last = None
    while True:
        time.sleep(3)
        st = call("GET", f"{api}/jobs/{jid}")
        if st["stageLabel"] != last:
            print(f"{time.time() - t0:5.0f}s {st['status']:<13} {st['stageLabel']}")
            last = st["stageLabel"]
        if st["status"] in ("DONE", "FAILED"):
            break
    if st["status"] == "FAILED":
        raise SystemExit(f"FAILED: {st.get('error')}")
    recipe = call("GET", f"{api}/recipes/{st['recipeId']}")
    print(f"recipe {st['recipeId']}: {recipe['title']} / {recipe.get('titleLocal')} in {time.time() - t0:.0f}s")
    for i in recipe["ingredients"]:
        print(f"  [{i['evidence']['t']:6.1f}s] {i['name']}: {i['quantity']['display']}  vague={i.get('vaguePhrase')!r} conf={i['confidence']}")
    for s in recipe["steps"]:
        print(f"  {s['n']}. [{s['tStart']:.0f}-{s['tEnd']:.0f}s] {s['text']}  cue={s.get('sensoryCue')!r}")
    Path(f"run-{st['recipeId']}.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
