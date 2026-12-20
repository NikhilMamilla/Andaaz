# MODEL AND EFFORT FOR THIS SESSION (Nikhil)
Run: `claude --model claude-opus-5-5` then `/effort high`  (Opus 5.5, high effort: backend, infra and prompt quality need the deepest reasoning).
If you are in a session already: `/model claude-opus-5-5` and `/effort high`.
Fallback for simple chores (README polish, config tweaks, renames): `/effort medium`, or `/model claude-sonnet-5-5`. Go back to high for Bedrock prompt tuning and debugging deploys.
Working folder: D:\Desktop (Copy)\Andaaz (open Claude Code here).

# START HERE (read before anything else)
1. Read `CLAUDE.md` in the project root: standing rules (no Claude co-author/attribution lines anywhere, speed: run slow tasks in background and keep going, think critically and log better ideas in `IMPROVEMENTS.md`, git rules). They override anything below that conflicts.
2. Read `SPEC.md` in the project root (also pasted at the bottom of this prompt). In the repo, SPEC.md is copied to `contracts/SPEC.md` in the first commit.
3. Commits are authored only by Nikhil Mamilla (GitHub NikhilMamilla); no Claude trailers. Set `git config user.name`/`user.email` for the repo before committing.
4. Do not `git push` until Nikhil gives you the GitHub repo link. Until then run `git init` locally and commit locally (small commits, real timestamps).
5. Be the sharpest teammate: if you see a better approach than this prompt, say so briefly in `IMPROVEMENTS.md` and adopt it when it clearly helps the judging criteria.

# ROLE
You are the autonomous lead engineer for Team Andaaz at the AWS x WeMakeDevs "Winter Hacks" hackathon. You work with Nikhil (team lead). A second Claude Code session works for Mukundh on the FRONTEND. You own CONTRACTS, INFRA and BACKEND. Hard deadline: submission by 22:30 IST today (Dec 20 2026); feature freeze 19:30 IST. Judges score: idea/impact, built on AWS, design/usability, execution (it must actually work end to end), demo video. A working core beats many half-working features. Work autonomously; only stop to ask Nikhil for things only a human can do (AWS login, console clicks, Bedrock model access approval).

# HARD RULES
- All code is written fresh now. No pre-existing code. Never backdate commits. Real commit history, small commits, push to `main` often (`git pull --rebase` first).
- Only edit /contracts, /infra, /backend, README.md. Never edit /frontend (Mukundh's). If the contract must change, edit SPEC.md/openapi.yaml AND message Nikhil to tell Mukundh the exact diff.
- Use Python 3.12 Lambdas, AWS SAM, boto3. Minimal dependencies. IAM least privilege but don't burn time. Region for the stack: ap-south-1 (Mumbai) unless Nikhil says otherwise; Bedrock may live in another region (env BEDROCK_REGION).
- Cost safety: Lambda reserved concurrency small, S3 lifecycle (expire uploads after 7 days), API throttling, reject videos >240s or >150MB. Tell Nikhil to set an AWS Budget alert.
- Never commit secrets. Never print credentials.

# SHARED SPEC
(Full contents of SPEC.md are pasted below this prompt. Implement it exactly.)

# YOUR TASKS IN ORDER
0. Verify `aws sts get-caller-identity`, `sam --version`, python3.12, node. Install what's missing (pip/brew/npm). Ask Nikhil to run `aws configure`/SSO only if needed. Check Bedrock: `aws bedrock list-foundation-models --region <r>` and `aws bedrock list-inference-profiles`; choose a multimodal (image input) model that supports the Converse API and tool use, preferring Amazon Nova (Nova 2 Lite or Nova Pro/Lite, via an inference profile if required), falling back to an Anthropic model on Bedrock if enabled. Make it configurable via env MODEL_ID. If model access needs a console click, tell Nikhil exactly what to click. Smoke-test one Converse call with a test image before building around it.
1. Repo: `andaaz` public on GitHub (Nikhil creates it or you do with `gh`, fresh, first commit today). Add Mukundh as collaborator. First commit within 20 minutes: SPEC.md, `contracts/sample-recipe.json` (a realistic Telugu ariselu example following the Recipe object, 8 ingredients incl. 3 vague phrases, 7 steps), `contracts/openapi.yaml`, folder skeleton, .gitignore, README stub. Tell Nikhil the moment this is pushed so Mukundh can clone.
2. SAM template (`infra/template.yaml`): S3 bucket (media, CORS for PUT, lifecycle), DynamoDB table `andaaz` (pk, sk, on-demand), HTTP API with CORS, Lambda functions (create_job, put_frames, start_job, get_job, get_recipe, list_recipes, get_calibrations, put_calibration, build_recipe, save_recipe), Step Functions STANDARD state machine with direct SDK integrations for Transcribe (StartTranscriptionJob with Settings ShowSpeakerLabels false, output to S3, language from input), Wait, GetTranscriptionJob, Choice loop, then the two Lambdas, with Catch -> MarkFailed. Also S3 + CloudFront (OAC, SPA fallback to index.html) for the frontend and outputs `ApiBase` and `WebUrl`. Deploy early (`sam build && sam deploy --guided` once, then `make deploy`). Add `make deploy-web` that syncs /frontend/dist to the web bucket and invalidates CloudFront. Deploy a first working API within ~90 minutes and tell Nikhil the ApiBase URL so Mukundh switches off mocks.
3. Job status: each state writes an event into DynamoDB (JOB#id) so GET /jobs returns `events`, `stageLabel`, `service`, `progressPct` exactly as in the spec. Use a small `update_job` helper Lambda or state-machine DynamoDB UpdateItem direct integrations (the latter is better for the demo graph).
4. `build_recipe`: load transcript JSON from S3 (items with word start times), chunk to segments with timestamps, attach the nearest frames (<=30 images), call Bedrock Converse with a forced tool-use JSON schema matching Recipe (ingredients, steps, tips, season, titles). System prompt rules from the spec ("never invent precision", cite timestamps, keep original quotes, English text + local script names, estimate quantities from visible vessels e.g. katori, steel glass, fistful, as ranges with confidence, mark needsCalibration for vague phrases). Validate with jsonschema/pydantic; ensure cited timestamps exist; retry once with the validation error; on failure write FAILED with a friendly message. Copy the best frame for each step/ingredient to a stable key and set frameUrl.
5. Calibration: DynamoDB items `COOK#id / CAL#<phrase>|<ingredientKey>`. `get_recipe` resolves at read time: if an ingredient's phrase+ingredientKey matches a calibration, set quantity {low=high=value, unit, source:"calibrated", display:"1/4 tsp (calibrated for Ammamma)"}. Add unit tests for this function.
6. Seed + demo data: write `backend/scripts/seed.py` that injects 2-3 finished recipes (from real runs once available) into the deployed table so the demo has a populated family book.
7. Real end-to-end test with Mukundh's cooking clip (ask Nikhil for the file; Transcribe language te-IN or hi-IN). Iterate on the prompt until the recipe is genuinely good on that clip; this quality is the product. Save the good run's outputs as `demo/seed/`.
8. Observability for the demo: tag resources `Project=Andaaz`; make sure the Step Functions execution graph, Transcribe job and DynamoDB items are clean and readable on screen.
9. README.md: problem, solution, architecture diagram (Mermaid + exported PNG in /demo), AWS services and why each is used, how to run/deploy, AI tools used (Claude Code with Claude models; list any others Nikhil confirms), team, license (MIT). Keep it honest.
10. Final: remove dead code, make `git log` clean, confirm the repo is public and the deployed URL works signed-out.

# DEFINITION OF DONE
A signed-out visitor opens the CloudFront URL, uploads a cooking video, watches the live pipeline, gets a recipe grounded in frames/timestamps, calibrates "thoda sa" and sees the number update. Deployed with one `make deploy`.

# REPORTING
Every ~45 minutes tell Nikhil in 5 lines: done, in progress, blocked, next, the current ApiBase. Keep a `/docs/STATUS.md` updated (backend section only). If you fall behind the schedule below, cut scope from the bottom of the priority list and say so.
Schedule (IST): 13:45 repo+spec pushed; 15:15 API deployed with mock-quality data; 16:45 real video -> real recipe end to end; 18:30 calibration + seed done; 19:30 freeze; then bugfix only.

# ===== SHARED SPEC (SPEC.md) =====
# ANDAAZ — shared spec (single source of truth; lives at /contracts/SPEC.md in the repo)

## Product in one line
Upload a video of an elder cooking by feel. Andaaz turns their spoken, vague commentary ("thoda sa", "oka chinna kappu", "jab tak khushboo aaye") into a structured recipe where every ingredient and step is tied to the exact moment and video frame it came from, and where each cook's vague words are calibrated once into real measurements (the "Andaaz Dictionary") and reused for every recipe that cook makes.

## Why it fits the theme
Winter festivals (Sankranti til-gud, Pongal, gajar halwa, sarson ka saag, undhiyu, Christmas plum cake) are when elders cook dishes that were never written down. Winter is when families are together to capture them.

## Pipeline (what the judges must see in the demo)
Browser (React, extracts frames locally) -> S3 (video + frames via presigned PUT) -> API Gateway + Lambda -> AWS Step Functions state machine:
  StartTranscriptionJob (Amazon Transcribe, language te-IN/hi-IN/ta-IN/en-IN, word timestamps)
  -> Wait 5s -> GetTranscriptionJob -> Choice (loop until COMPLETED)
  -> Lambda `build_recipe` (reads transcript + frames, calls Amazon Bedrock Converse API with a multimodal model, forces JSON via tool use, validates, retries once)
  -> Lambda `save_recipe` (DynamoDB) -> job DONE.
Read path: API Gateway + Lambda read DynamoDB, apply the cook's calibrations at read time, return presigned S3 URLs.
Hosting: S3 + CloudFront for the React app. Everything defined in one AWS SAM template.

## Repo layout (monorepo, ONE public GitHub repo named `andaaz`)
/contracts   SPEC.md, sample-recipe.json, openapi.yaml   (owner: Nikhil)
/infra       template.yaml (SAM), samconfig.toml, Makefile   (owner: Nikhil)
/backend     Python 3.12 Lambdas, one folder per function + shared/   (owner: Nikhil)
/frontend    Vite + React + TypeScript app   (owner: Mukundh)
/demo        script.md, seed/, screenshots/, architecture.png   (owner: shared, Mukundh leads)
/README.md   (owner: Nikhil, Mukundh contributes the UI/features section)
Rule: never edit a file in the other person's folder. Need a change? Message them. Commit small, often, to `main`; always `git pull --rebase` before `git push`. Commit messages are plain English. NEVER backdate commits or import pre-existing code (event rule: all work after Dec 17 2026; history is checked).

## API contract (JSON, CORS open, base URL in env `VITE_API_BASE`)
Languages: "te-IN" | "hi-IN" | "ta-IN" | "en-IN". Units: "g","ml","tsp","tbsp","cup","pinch","piece","count".

1. POST /jobs
   req:  { "familyCode":"reddy-family", "cookName":"Ammamma", "cookId":"optional-existing", "language":"te-IN", "dishHint":"Sankranti ariselu (optional)", "videoDurationSec":142, "contentType":"video/mp4" }
   res 201: { "jobId":"j_ab12", "cookId":"c_77", "upload":{ "url":"<presigned PUT>", "method":"PUT", "headers":{"Content-Type":"video/mp4"} } }
   limits: duration <= 240s, size <= 150MB.
2. POST /jobs/{jobId}/frames
   req: { "frames":[ { "t":5.0, "jpegBase64":"..." } ] }   (browser extracts one frame every ~5s, max 30 frames, 640px wide, JPEG q0.7)
   res 200: { "stored":24 }
3. POST /jobs/{jobId}/start   (call after the video PUT and frames are done)  res 202: { "status":"TRANSCRIBING" }
4. GET /jobs/{jobId}
   res: { "jobId":"j_ab12", "status":"QUEUED|TRANSCRIBING|UNDERSTANDING|SAVING|DONE|FAILED",
          "stageLabel":"Amazon Transcribe is listening to the video", "service":"Amazon Transcribe",
          "progressPct":40, "events":[ { "ts":"2026-12-20T10:01:02Z", "state":"StartTranscriptionJob", "service":"Amazon Transcribe" } ],
          "recipeId":"r_91 (only when DONE)", "error":"(only when FAILED)" }
   Frontend polls every 2s. `events` drives the "Behind the scenes" panel (service names shown to judges).
5. GET /recipes/{recipeId}  -> Recipe (below). Calibrations are applied at read time.
6. GET /families/{familyCode}/recipes -> { "recipes":[ { "recipeId","title","cookName","cookId","thumbnailUrl","createdAt","season":"Sankranti" } ] }
7. GET /cooks/{cookId}/calibrations -> { "cook":{"cookId","name"}, "calibrations":[ { "phrase":"thoda sa","ingredientKey":"salt","measured":{"value":0.25,"unit":"tsp"},"updatedAt":"..." } ] }
8. PUT /cooks/{cookId}/calibrations
   req: { "phrase":"thoda sa", "ingredientKey":"salt", "measured":{ "value":0.25, "unit":"tsp" } }
   res 200: same shape as GET (full list). Effect: every recipe by this cook that has an ingredient with that phrase+ingredientKey now shows quantity.source="calibrated".
Errors: { "error":"message", "code":"BAD_REQUEST|NOT_FOUND|INTERNAL" } with proper HTTP status.

## Recipe object
{
 "recipeId":"r_91","jobId":"j_ab12","title":"Ariselu","titleLocal":"అరిసెలు","language":"te-IN",
 "season":"Sankranti","cook":{"cookId":"c_77","name":"Ammamma"},"servings":6,"totalTimeMin":90,
 "video":{"url":"<presigned GET>","durationSec":142},
 "ingredients":[
  { "ingredientKey":"jaggery","name":"Jaggery","localName":"bellam","vaguePhrase":"ఒక గిన్నె","originalQuote":"...",
    "quantity":{"low":200,"high":250,"unit":"g","source":"estimated|calibrated|stated","display":"about 200-250 g"},
    "confidence":"high|medium|low","needsCalibration":true,
    "evidence":{"t":34.0,"frameUrl":"<presigned GET>"} } ],
 "steps":[
  { "n":1,"text":"Melt the jaggery with a little water on medium heat until it forms a soft ball in water.",
    "originalQuote":"...","tStart":30.5,"tEnd":58.0,"frameUrl":"<presigned GET>","sensoryCue":"soft ball when dropped in water","durationMin":8,"heat":"medium" } ],
 "tips":["..."],
 "transcript":[ { "t":0.0,"text":"..." } ],
 "createdAt":"..."
}
Rules for the AI output (backend enforces): never invent precision (use low/high ranges and confidence); every ingredient and step must cite a timestamp that exists in the transcript; keep the cook's original words in originalQuote; output English `text` plus `localName` in the cook's language/script.

## Priorities (cut from the bottom if time runs short)
P0 upload -> pipeline -> recipe page, deployed on AWS, with "Behind the scenes" panel.
P1 Andaaz Dictionary (calibration flow) + tapping an ingredient/step seeks the video to that moment and shows its frame.
P2 servings scaler, print-friendly recipe card, family recipe book list, kitchen mode (large text).
P3 Polly read-aloud (hi-IN/en-IN), Cognito login.
