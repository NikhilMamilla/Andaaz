#!/usr/bin/env bash
# Hit every API route of a deployed stack. Usage: bash backend/scripts/api_smoke.sh <ApiBase> [video.mp4] [frame.jpg]
# With a video, it also uploads it and starts the real pipeline, then polls the job.
set -uo pipefail
API="${1:?ApiBase}"; VIDEO="${2:-}"; FRAME="${3:-}"
PY="${PYTHON:-python}"; export PYTHONIOENCODING=utf-8  # Windows consoles default to cp1252 and turn Telugu into ?
pass=0; fail=0
j() { "$PY" -c "import sys,json; d=json.load(sys.stdin); print(eval(sys.argv[1], {}, {'d': d}))" "$1"; }
check() { # name expected_status actual_status body
  if [ "$2" = "$3" ]; then pass=$((pass+1)); echo "ok   $1 ($3)"; else fail=$((fail+1)); echo "FAIL $1: expected $2 got $3: $4"; fi
}
call() { # method path [json]
  # Body goes through a file: on Windows, non-ASCII text in curl's argv is mangled to '?'.
  local out tmp; tmp=$(mktemp); printf '%s' "${3:-}" > "$tmp"
  out=$(curl -s -w '\n%{http_code}' -X "$1" "$API$2" -H 'content-type: application/json' ${3:+--data-binary "@$tmp"}); rm -f "$tmp"
  BODY=$(printf '%s' "$out" | sed '$d'); CODE=$(printf '%s' "$out" | tail -n1)
}

call GET /families/reddy-family/recipes;              check "list family recipes" 200 "$CODE" "$BODY"
RID=$(printf '%s' "$BODY" | j "d['recipes'][0]['recipeId'] if d['recipes'] else ''")
if [ -n "$RID" ]; then
  call GET "/recipes/$RID";                            check "get recipe" 200 "$CODE" "$BODY"
  COOK=$(printf '%s' "$BODY" | j "d['cook']['cookId']")
  ING=$(printf '%s' "$BODY" | j "[(i['vaguePhrase'], i['ingredientKey']) for i in d['ingredients'] if i.get('vaguePhrase')][0]")
  PHRASE=$(printf '%s' "$ING" | "$PY" -c "import sys,ast; print(ast.literal_eval(sys.stdin.read())[0])")
  KEY=$(printf '%s' "$ING" | "$PY" -c "import sys,ast; print(ast.literal_eval(sys.stdin.read())[1])")
  call GET "/cooks/$COOK/calibrations";                check "get calibrations" 200 "$CODE" "$BODY"
  call PUT "/cooks/$COOK/calibrations" "{\"phrase\":\"$PHRASE\",\"ingredientKey\":\"$KEY\",\"measured\":{\"value\":220,\"unit\":\"g\"}}"
  check "put calibration" 200 "$CODE" "$BODY"
  call GET "/recipes/$RID"
  SRC=$(printf '%s' "$BODY" | j "[i['quantity']['source'] for i in d['ingredients'] if i['ingredientKey']=='$KEY'][0]")
  check "calibration applied at read time" calibrated "$SRC" "$BODY"
fi
call GET /recipes/r_nope;                               check "missing recipe 404" 404 "$CODE" "$BODY"
call GET /jobs/j_nope;                                  check "missing job 404" 404 "$CODE" "$BODY"
call GET /cooks/c_nope0/calibrations;                   check "missing cook 404" 404 "$CODE" "$BODY"
call POST /jobs '{"familyCode":"x","cookName":"A","language":"fr-FR","videoDurationSec":10}'; check "bad language 400" 400 "$CODE" "$BODY"
call POST /jobs '{"familyCode":"x","cookName":"A","language":"te-IN","videoDurationSec":999}'; check "too long 400" 400 "$CODE" "$BODY"
call POST /jobs 'not json';                             check "bad json 400" 400 "$CODE" "$BODY"

call POST /jobs '{"familyCode":"smoke-test","cookName":"Tester","language":"hi-IN","videoDurationSec":30,"contentType":"video/mp4"}'
check "create job" 201 "$CODE" "$BODY"
JOB=$(printf '%s' "$BODY" | j "d['jobId']"); URL=$(printf '%s' "$BODY" | j "d['upload']['url']")
call POST "/jobs/$JOB/start";                           check "start without video 400" 400 "$CODE" "$BODY"
if [ -n "$FRAME" ]; then
  B64=$("$PY" -c "import base64,sys; print(base64.b64encode(open(sys.argv[1],'rb').read()).decode())" "$FRAME")
  call POST "/jobs/$JOB/frames" "{\"frames\":[{\"t\":5.0,\"jpegBase64\":\"$B64\"},{\"t\":10.0,\"jpegBase64\":\"$B64\"}]}"
  check "post frames" 200 "$CODE" "$BODY"
fi
call POST "/jobs/$JOB/frames" '{"frames":[{"t":1,"jpegBase64":"aGVsbG8="}]}'; check "non-jpeg frame 400" 400 "$CODE" "$BODY"
call GET "/jobs/$JOB";                                  check "get job" 200 "$CODE" "$BODY"

if [ -n "$VIDEO" ]; then
  code=$(curl -s -o /dev/null -w '%{http_code}' -X PUT -H 'Content-Type: video/mp4' --data-binary "@$VIDEO" "$URL")
  check "PUT video to S3" 200 "$code" ""
  call POST "/jobs/$JOB/start";                         check "start job" 202 "$CODE" "$BODY"
  for i in $(seq 1 90); do
    sleep 5; call GET "/jobs/$JOB"
    st=$(printf '%s' "$BODY" | j "d['status']"); echo "  ${i}: $st $(printf '%s' "$BODY" | j "d.get('stageLabel')")"
    case "$st" in DONE|FAILED) break;; esac
  done
  check "pipeline finished" DONE "$st" "$BODY"
fi
echo "passed=$pass failed=$fail job=$JOB"
[ "$fail" = 0 ]
