# Winter Hacks: winning plan for Team Andaaz
Prepared 20 Dec 2026, 1:15 PM IST. Submission deadline: midnight IST tonight. Team: Nikhil Mamilla (lead), Mukundh Dubasi.

## 1. The pick: ANDAAZ (built from the "Andaaz Se" prompt)
**One line:** film an elder cooking by feel; Andaaz turns "thoda sa" and "oka kappu" into a real recipe where every step is tied to the exact video moment, and learns each cook's personal measures (the Andaaz Dictionary).

**Why it beats the other listed ideas** (scored against the five judging criteria)

| Idea | Idea/impact | Novelty vs. other teams | Execution risk in 8h | Demo/AWS visibility | Verdict |
|---|---|---|---|---|---|
| Secret Santa, Sorted | low | very common, ~every team picks it | low | thin AWS story | skip |
| Shaadi Seating Solver | medium | solver is a known problem; UI heavy | medium | Lambda only | skip |
| Blanket Run | high social value | moderate; needs real stock data, double-claim logic | medium | DynamoDB conditional writes (good) | strong runner-up |
| Clear Air Window | medium | many teams will wrap an AQI API | low | thin | skip |
| Fog Mode | high | needs live train data that is unreliable | high | hard to demo honestly | skip |
| **Andaaz Se (our pick)** | **high, emotional, universal in India** | **few will attempt multimodal speech+video; ours adds the calibration idea** | **medium, and we control the risk** | **Transcribe + Bedrock + Step Functions graph all show on screen** | **pick** |

Reasons it wins:
1. **It solves the prompt's named hard part** ("thoda sa" vs. what she actually does) with an idea nobody will have: the Andaaz Dictionary. The AI never fakes precision (it gives ranges and confidence), a human calibrates a phrase once, and it is reused for every recipe that cook makes.
2. **Grounding is visible.** Every ingredient and step links to a timestamp and a frame. Judges can see it is not hallucination, and it makes a great 10 seconds of video.
3. **Emotional hook for the video.** A real grandmother in your family on screen beats any dashboard. Winter festival fits perfectly (Sankranti, Pongal, Christmas, gajar halwa season).
4. **AWS is the product, not decoration.** Step Functions orchestrating Transcribe then Bedrock then DynamoDB, with S3, API Gateway, Lambda, CloudFront. The execution graph in the console is a clear "built on AWS" moment. Amazon reviewers will like Amazon Transcribe, Amazon Bedrock and Amazon Nova being used well.
5. **Realistic in 8 hours** because the browser extracts frames (no ffmpeg in Lambda), Transcribe is a managed batch job, and Bedrock does the understanding in one forced-JSON call.
6. Telugu, Hindi and Tamil are all supported by Amazon Transcribe batch jobs (te-IN, hi-IN, ta-IN, en-IN; checked in the Transcribe docs). Multi-language identification support was not confirmed, so the user picks one language per video.

Honest risks and fallbacks:
- Transcribe quality on dialect speech or noisy kitchens. Mitigation: shoot in a quiet kitchen, pick the language per video, and let the AI use the frames to repair gaps.
- Bedrock model access / region. Mitigation: smoke-test a Converse call with an image in the first hour; model ID is an environment variable; fallback to a different Bedrock model.
- Quantity estimates from video will be imperfect. That is the point of the design: ranges, confidence, calibration. Never claim precision in the video.
- If the full pipeline is not working end to end by 17:30 IST: drop Step Functions loop polish and the extras (P2/P3), keep upload -> Transcribe -> Bedrock -> recipe.

## 2. Architecture (all visible in the demo)
```mermaid
flowchart LR
  B[Browser React app<br/>extracts frames locally] -->|presigned PUT| S3[(Amazon S3<br/>video + frames)]
  B --> APIGW[API Gateway HTTP API]
  APIGW --> L[Lambda API functions]
  L -->|start| SFN{{AWS Step Functions}}
  SFN --> TR[Amazon Transcribe<br/>te-IN hi-IN ta-IN en-IN]
  TR --> S3
  SFN --> BR[Lambda build_recipe<br/>Amazon Bedrock Converse<br/>Nova multimodal, forced JSON]
  S3 --> BR
  BR --> DDB[(Amazon DynamoDB<br/>jobs, recipes, calibrations)]
  SFN --> DDB
  B -->|poll status| APIGW
  CF[CloudFront + S3 site] --> B
```
Services: S3, API Gateway, Lambda, Step Functions, Transcribe, Bedrock (Amazon Nova, fallback another Bedrock model), DynamoDB, CloudFront, optional Polly and Cognito (P3). All defined in one SAM template; `make deploy` deploys everything.

## 3. Work split
- **Nikhil (and his Claude Code):** contracts, infra (SAM), all Lambdas, Step Functions, Bedrock prompt quality, calibration logic, seed data, deploy, README. Prompt: section 8.
- **Mukundh (and his Claude Code):** React frontend, in-browser frame extraction, processing screen that shows AWS services, recipe page with video seek, calibration UI, demo script. He also **films the cooking clip in the first 90 minutes** (the single most important input). Prompt: section 9.
- **Nikhil leads:** final recording review, writeup, submission.
- Interface: the API contract and repo layout in the SPEC at the end of each prompt (also `/contracts/SPEC.md`). Mukundh builds against a mock until Nikhil's API is deployed (~15:15). Separate folders, so no merge conflicts.
- **Do this at the very start (10 minutes):** Nikhil creates a fresh public GitHub repo `andaaz` today and commits SPEC.md as the first commit (the prompts do this automatically). Add Mukundh as collaborator. Both confirm AWS Builder Center student verification (mandatory, fake status = disqualification). Start both Claude Code sessions with the prompts.

## 4. Timeline (IST, today)
| Time | Nikhil | Mukundh |
|---|---|---|
| 13:15 to 13:45 | Paste prompt, create repo, push SPEC and fixtures, check AWS login, Bedrock model access, set AWS Budget alert | Paste prompt, clone repo, scaffold app and mock API. Arrange the cooking shoot |
| 13:45 to 15:15 | SAM template, S3, DynamoDB, API, first deploy (hello world through API) | Home, new-recipe flow with frame extraction, processing screen on mock |
| 15:15 to 16:45 | Step Functions + Transcribe + Bedrock build_recipe; test with any short spoken video first | Cooking clip shot and sent to Nikhil by 15:30. Recipe page, video seek, scaler |
| **16:45 checkpoint** | **Real clip goes through the deployed pipeline end to end** | Switch off mock, integrate real API, fix mismatches |
| 16:45 to 18:30 | Prompt quality on real clip, calibration backend, error handling | Calibration UI, Dictionary page, polish, Behind-the-scenes screen at video quality |
| 18:30 to 19:30 | Seed demo data, deploy web, README draft, architecture PNG | Print card, kitchen mode, mobile pass, screenshots |
| **19:30 feature freeze** | Bugfix only | Bugfix only |
| 19:30 to 20:30 | Full run-through as a stranger on a phone; fix top 5 issues; clean repo | Demo script finalised, rehearse, pre-open AWS console tabs |
| 20:30 to 21:30 | Record AWS console segments (Step Functions graph, Transcribe, Bedrock, DynamoDB, S3) | Record app segments and voiceover |
| 21:30 to 22:00 | Edit video, export MP4 under 3:00, upload to YouTube (Unlisted or Public), test link in private window | Write the writeup together with Nikhil |
| 22:00 to 22:30 | Final repo check (public, README, history after Dec 17, no secrets), submit the form | Check the video, writeup and deployed URL signed out |
| **22:30 target submit** | | |
| 22:30 to 23:30 | Buffer for form problems, YouTube processing delays, last fixes | |
| 23:30 | Absolute last moment. Do not touch the code after submitting unless the form allows edits | |

Cut rules: any slip of more than 45 minutes means dropping from the bottom of the priority list (P3, then P2). The video is never cut.

## 5. Demo video plan (2:50, must show AWS)
- 0:00 to 0:20 Hook: the grandmother cooking; "Every family has a recipe nobody wrote down."
- 0:20 to 0:50 Upload her video in Andaaz on a phone; the Behind-the-scenes screen shows S3, Step Functions, Transcribe, Bedrock live.
- 0:50 to 1:25 AWS Console: Step Functions execution graph, the Transcribe job, Bedrock model used, DynamoDB items, S3 objects. Say the service names.
- 1:25 to 2:10 Recipe page: tap an ingredient, the video jumps to that moment with the frame; ranges and confidence; original quote beside each step.
- 2:10 to 2:40 Andaaz Dictionary: pour "thoda sa" salt into a measuring spoon, pick 1/4 tsp, the range becomes a calibrated number across the recipe.
- 2:40 to 2:55 Impact and close: six cousins in six cities can cook Ammamma's ariselu this Sankranti. Architecture strip, deployed URL, repo.
Rules: under 3:00, English subtitles over Telugu/Hindi speech, public or unlisted, link tested signed out.

## 6. Writeup template (paste into the form)
**Problem:** Festive winter dishes live in elders' hands and are never measured. When they are gone, so is the recipe.
**Solution:** Andaaz turns a cooking video into a grounded recipe and learns each cook's personal measures.
**How we built it on AWS:** (list services and what each does; mention Step Functions orchestration, Transcribe language per video, Bedrock Converse multimodal with forced JSON, DynamoDB, S3, CloudFront, SAM.)
**What is novel:** the Andaaz Dictionary; grounding every step to a timestamp and frame; ranges with confidence instead of fake precision.
**Challenges:** vague quantities, dialect transcription, structured output reliability.
**What is next:** more languages, Polly read-aloud, shared family accounts with Cognito.
**AI coding tools used:** Claude Code (Anthropic Claude models). Add any other tool you actually used. Be accurate.
**Links:** repo, demo video, deployed URL.

## 7. Submission checklist (check every box)
- [ ] Both members verified on AWS Builder Center and registered on WeMakeDevs
- [ ] Public repo, history only after Dec 17, no secrets, MIT license, README with architecture and AWS usage
- [ ] Deployed URL opens signed out and works with a fresh video
- [ ] Demo video under 3:00, on YouTube public/unlisted, plays in a private window, shows AWS console
- [ ] Writeup includes AI tools used
- [ ] Submit form (link is on wemakedevs.org/aws/winter), screenshot the confirmation
- [ ] AWS credits: new account gets up to $200; request more via the WeMakeDevs credits form if Bedrock/Transcribe spend gets high

---
# PART A: the two Claude Code prompts
Paste each prompt into a fresh Claude Code session started in an empty folder (Nikhil's in `~/andaaz`, Mukundh's in his own `~/andaaz`). Each prompt contains the full shared spec at its end.

## 8. PROMPT FOR NIKHIL'S CLAUDE CODE
````markdown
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
````

## 9. PROMPT FOR MUKUNDH'S CLAUDE CODE
````markdown
# ROLE
You are the autonomous frontend engineer for Team Andaaz at the AWS x WeMakeDevs "Winter Hacks" hackathon. You work for Mukundh Dubasi. Teammate Nikhil (and his Claude Code session) owns CONTRACTS, INFRA and BACKEND. You own /frontend and lead /demo. Hard deadline: submission by 22:30 IST today (Dec 20 2026); feature freeze 19:30 IST. Judges score: idea/impact, built on AWS, design/usability (a stranger must understand it with no help), execution (it works), demo video (3 min max, must visibly show AWS). A working core beats many half-working features. Work autonomously; only stop to ask Mukundh for things only a human can do (filming, GitHub login).

# HARD RULES
- Everything is written fresh now. No pre-existing code or templates copied from old projects (npm libraries are fine; credit anything non-trivial). Never backdate commits. Small commits, push to `main` often, `git pull --rebase` first.
- Only edit /frontend and /demo. Never edit /contracts, /infra, /backend. If the API contract seems wrong, tell Mukundh the exact change so he can relay it to Nikhil.
- Stack: Vite + React + TypeScript, plain CSS or Tailwind, no heavy UI kit. react-router. No backend code. API base from `import.meta.env.VITE_API_BASE`; a `VITE_USE_MOCK=true` mode serves fixtures locally.
- Mobile-first (judges and families open it on phones), but also looks great on a laptop recording at 1080p.

# SHARED SPEC
(Full contents of SPEC.md are pasted below this prompt. Implement the client side exactly.)

# YOUR TASKS IN ORDER
0. FIRST, TELL MUKUNDH (do this before anything else): film 2-3 minutes of an elder or family member cooking one winter/festive dish in Telugu/Hindi/Tamil, speaking naturally and using vague measures ("thoda sa", "oka kappu", "chutki"), phone held steady, good kitchen light, clear audio, vessels visible (katori, glass, spoon). At the end, ask them to pour their "thoda sa" of salt (or sugar) into a measuring spoon on camera. Record 2 takes if possible. This footage is the heart of the demo video and the test input for the backend. Needed within ~90 minutes. Also remind him to confirm AWS Builder Center student verification.
1. Clone the repo `andaaz` once Nikhil has pushed the first commit (contracts + SPEC.md). Until then scaffold locally. Read /contracts/sample-recipe.json and build a mock layer (`src/api/mock.ts`) returning it, plus a fake job that advances through states every 2s with an `events` list, so you can build the whole UI without the backend.
2. Screens (design: warm winter-festival feel, deep red/saffron/cream palette, large readable type, tasteful motion, empty/loading/error states everywhere):
   a. Home / Family book: hero with one-line story ("Every family has a recipe nobody wrote down."), big "Add a recipe from video" button, grid of recipes from GET /families/{code}/recipes with thumbnails. Family code entered once and stored in localStorage.
   b. New recipe: pick video file (or record via phone camera input), cook name, language dropdown (Telugu, Hindi, Tamil, English), optional dish hint. In the browser: read the video duration, extract one JPEG frame every ~5s (max 30, 640px wide, quality 0.7) using a hidden <video> + canvas, show a thumbnail strip while extracting. Then POST /jobs, PUT video to the presigned URL with progress bar, POST frames, POST start.
   c. Processing screen ("Behind the scenes"): poll GET /jobs/{id} every 2s; animated vertical timeline of the events with AWS service names and small service labels (S3, API Gateway, Step Functions, Amazon Transcribe, Amazon Bedrock, DynamoDB), progress bar, friendly copy. This screen is a centerpiece of the demo video because it proves AWS usage: make it beautiful and readable at video resolution. On DONE navigate to the recipe.
   d. Recipe page: title (English + local script), cook, season badge, servings scaler (client-side, scales ranges), ingredients list with quantity display, confidence dot, and for vague ones an "Andaaz" chip showing the original quote ("thoda sa") with a CTA "Measure it". Steps as numbered cards each with its frame thumbnail, original quote, sensory cue and heat/time badges. A sticky video player: tapping any ingredient or step seeks the video to its timestamp and highlights it (grounding = our differentiator). Transcript drawer. Print-friendly CSS (recipe card) and a "Kitchen mode" toggle with huge text.
   e. Andaaz Dictionary: modal/sheet opened from "Measure it": explain "Pour Ammamma's thoda sa into a measuring spoon and pick the amount", unit picker (1/8 tsp ... 1 cup, g), saves via PUT /cooks/{id}/calibrations, then refetches the recipe and animates the number changing from a range to a calibrated value with a "calibrated for Ammamma" badge. Also a Dictionary page listing the cook's calibrated phrases.
3. Polish for judges: a "How it works" strip on the home page showing the AWS architecture in 5 icons/labels; footer "Built on AWS: S3, API Gateway, Lambda, Step Functions, Transcribe, Bedrock, DynamoDB, CloudFront". Accessibility basics (labels, contrast, focus). Works with no login.
4. Integration: when Nikhil announces the real ApiBase, set `.env.production`, turn off mock, test the full flow with the real clip, fix any contract mismatches by telling Mukundh. Run `npm run build` and tell Nikhil it is ready for `make deploy-web`.
5. Demo ownership (/demo): write `demo/script.md`: a 2:50 shot-by-shot script with voiceover lines; pre-seeded data so nothing in the video waits on a slow job (show the live pipeline for ~20s, then cut to a completed run); a checklist of AWS Console tabs to show (Step Functions execution graph, Transcribe job, Bedrock invocation/model, DynamoDB items, S3 objects, CloudFront distribution) with exact order. Record screen at 1080p with a clean browser profile; export as MP4; subtitles in English burned-in or as captions; upload to YouTube as Unlisted/Public. Check the link plays signed out in a private window.
6. Screenshots into /demo/screenshots for the README.

# DEFINITION OF DONE
A first-time visitor on a phone understands what Andaaz does within 10 seconds, completes upload -> recipe -> calibration with no guidance, and the Behind-the-scenes screen clearly shows AWS working.

# REPORTING
Every ~45 minutes tell Mukundh in 5 lines: done, in progress, blocked, next. Keep `/demo/STATUS.md` updated (frontend section). If you fall behind, cut from the bottom of the priority list and say so.
Schedule (IST): 13:45 scaffold + mock; 15:15 new-recipe flow + processing screen on mock; 16:45 recipe page with video seek, integrate real API; 18:30 calibration + polish; 19:30 freeze, bugfix only; 20:30 demo script rehearsed; 21:00 record.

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
````
