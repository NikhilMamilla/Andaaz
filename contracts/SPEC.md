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
