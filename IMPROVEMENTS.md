# IMPROVEMENTS

Short notes where a better idea than the plan exists. Format: idea, why it helps judging, time cost, adopted or not. Both Claude sessions append here (Nikhil's session owns the file; Mukundh's session sends entries via Mukundh).

## Seed notes from planning (verify, adopt if they hold up)
- Transcribe quality risk: te-IN/ta-IN accuracy on noisy kitchen audio may be weak. Test the real clip early (by 16:45). If poor, prefer hi-IN/en-IN for the demo clip, or send the audio straight to a multimodal Bedrock model as a fallback. Why: execution score depends on a recipe that is actually good.
- Keep Step Functions STANDARD, not EXPRESS: the execution graph is the best visual proof of AWS use for the demo video.
- Pre-seed 2-3 finished recipes so the family book never looks empty and the video never waits on a slow job.
- Show the calibration moment ("thoda sa" turns into 1/4 tsp and updates across recipes) as the demo climax; it is the differentiator.

## Backend decisions (Nikhil's session, 20 Dec)
- **No `sam build`.** All Lambdas share `backend/src/` and use only boto3 (already in the Lambda runtime), so `sam deploy` zips the source directly. Why: no local Python 3.12 or Docker needed on Windows, deploys are seconds faster. Cost: none. Adopted. (Spec said one folder per function + shared/; one shared folder is simpler with the same result.)
- **One API Lambda for all 8 routes** instead of 8 functions. Why: one log group to debug, shared warm container, smaller template. Pipeline functions (`build_recipe`, `save_recipe`) stay separate so the Step Functions graph names them. Adopted.
- **Deterministic cookId** = hash(familyCode + cookName) when the client does not send one. Why: the same grandmother in the same family automatically keeps her Andaaz Dictionary across recipes without the frontend tracking ids. No contract change (cookId stays optional). Adopted.
- **Media kept 45 days, not 7.** Why: judging happens after the event; recipe frames and videos must still load when judges open the app. Cost: pennies. Adopted.
- **No Lambda reserved concurrency.** New AWS accounts often have a 10-execution account limit, and reserving any fails the deploy. Cost safety comes from API throttling (20 rps, burst 50) and input limits instead. Adopted.
- **Server owns the quantity `display` text and the calibration flags**, not the model. The model returns low/high/unit; code builds "about 200-250 g", forces vague phrases to `estimated` + `needsCalibration`, and snaps every cited time to a real transcript timestamp. Why: the "never invent precision" rule is enforced, not hoped for. Adopted.
- **Risk: iPhone .mov uploads.** Transcribe does not list MOV as a format. The API stores `video/quicktime` under a `.mp4` key (same ISO container); if Transcribe rejects real iPhone clips, the frontend should record/upload MP4 or WebM. Test with the real clip.
- **Contract note for Mukundh:** `vaguePhrase`, `originalQuote`, `heat`, `sensoryCue`, `durationMin`, `frameUrl`, `season`, `titleLocal` can be `null`. `GET /families/{code}/recipes` items also carry `titleLocal`.
- **AWS account verification hold (14:15).** The new account (ap-south-1) is blocked on Bedrock ("account is being verified, usually < 2 hours"), Transcribe (SubscriptionRequired) and CloudFront (account must be verified). Core stack (S3, API Gateway, Lambda, Step Functions, DynamoDB) deploys fine. CloudFront is now behind `EnableCdn` (default false); turn on with `make deploy OVERRIDES="EnableCdn=true"` once verified. Plan B if still blocked at ~16:00: deploy the same template to an older, verified AWS account (one command, ~5 min) and point the frontend at that ApiBase.

## Proposed: low-risk features that raise the judging score (16:00, Nikhil's session)
None of these needs Transcribe, Bedrock or CloudFront, and none changes the API contract: they use fields every recipe already has (`confidence`, `originalQuote`, `tStart`, `transcript`, `events`). Servings scaling, print card and a collapsed transcript already exist, so they are not listed. Ordered by score per minute.

1. **Grounding summary strip** at the top of the recipe page (Mukundh, ~10 min). One mono line computed client-side: `8 INGREDIENTS · 7 STEPS · ALL LINKED TO THE VIDEO · 3 TO MEASURE`, with a tiny legend for the confidence marks. Why: a judge gets the "never invents precision" idea in one glance, before scrolling. Criteria: idea, usability.
2. **Live transcript with tap-to-seek** (Mukundh, ~20 min). Open the transcript by default on desktop, make each line a button that seeks the video, and highlight the line being spoken (`timeupdate` against `transcript[].t`). Indic text in Noto, `lang` set. Why: it shows the evidence behind every step and makes the Telugu visible on camera. Criteria: execution, design, demo.
3. **Pipeline timings** on the job page and as a footnote on the recipe (Mukundh, ~15 min). From `events[].ts`: `Amazon Transcribe 41 s · Amazon Bedrock 12 s · total 1 min 8 s`. Why: concrete proof of the AWS pipeline with real numbers; good for the demo video and the "built on AWS" score. Criteria: AWS, execution.
4. **Share with family** button (Mukundh, ~10 min). `navigator.share({title, url})` where supported (opens WhatsApp on phones), else copy link and toast `Link copied`. Why: the whole point is passing recipes down; it also gives judges a link to open on their phone. Criteria: impact, usability.
5. **Evaluation script** `backend/scripts/eval_recipe.py` (Nikhil, ~30 min, after the real clip runs). Compares a generated recipe with a hand-written reference JSON: ingredient precision/recall by name match, timestamp within 5 s, true amount inside the predicted range. Fills the results table in `docs/RESEARCH.md` with real numbers instead of TBD. Criteria: execution, research depth.

Not proposed: anything needing new AWS services (Polly read-aloud, Cognito), or the vessel calibration idea (needs a contract change); both stay on the roadmap.
