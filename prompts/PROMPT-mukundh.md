# MODEL AND EFFORT FOR THIS SESSION (Mukundh)
Run: `claude --model claude-sonnet-5-5` then `/effort high`  (Sonnet 5.5, high effort: fast and strong for frontend iteration). If the UI/design work gets stuck, switch to `/model claude-opus-5-5` for that task.
Fallback for simple chores (copy edits, CSS nudges, screenshots, README text): `/effort medium`.
Working folder: your local clone of the `andaaz` repo (clone it after Nikhil sends the link); until then use a scratch folder and move the files in once cloned.

# START HERE (read before anything else)
1. Read `CLAUDE.md` in the project root: standing rules (no Claude co-author/attribution lines anywhere, speed: run slow tasks in background and keep going, think critically and log better ideas in `IMPROVEMENTS.md`, git rules). They override anything below that conflicts.
2. Read `SPEC.md` in the project root (also pasted at the bottom of this prompt). In the repo, SPEC.md is copied to `contracts/SPEC.md` in the first commit.
3. Commits are authored only by Mukundh Dubasi; no Claude trailers. Set `git config user.name`/`user.email` for the repo before committing.
4. Do not `git push` until the repo is cloned from Nikhil's link (you are a collaborator).
5. Be the sharpest teammate: if you see a better approach than this prompt, say so briefly in `IMPROVEMENTS.md` and adopt it when it clearly helps the judging criteria.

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
