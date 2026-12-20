# Status (backend section, updated by Nikhil's session)

| Time (IST) | Done | In progress | Blocked | Next |
|---|---|---|---|---|
| 14:00 | Repo + spec + contracts pushed; backend Lambdas, Step Functions ASL, SAM template, README draft; 8 unit tests pass; AWS + SAM CLI installed in .venv | Template lint | AWS credentials not configured on this machine | First deploy, Bedrock smoke test |

| 14:20 | Bedrock smoke test written; Nova 2 Lite (global profile) chosen; CloudFront made optional | Deploying core stack | AWS account verification blocks Bedrock, Transcribe, CloudFront | API smoke test, seed, pipeline test once verified |
| 14:40 | Core stack deployed (S3, HTTP API, Lambda, Step Functions, DynamoDB); sample recipe seeded in reddy-family; 15/15 API route checks pass incl. calibration-at-read-time; CORS, presigned upload, pipeline start and failure path verified | Waiting for AWS account verification | Transcribe + Bedrock + CloudFront still blocked by AWS | Real-video pipeline test, CloudFront, prompt tuning |
| 15:00 | Plan B deploy script, export/restore of demo runs, real-clip runner (frames via bundled ffmpeg), writeup, submission checklist, console-tab checklist; validation hardened and redeployed | Waiting for AWS verification | Transcribe + Bedrock + CloudFront still blocked; demo clip not received yet | Real clip run + prompt tuning the moment both arrive |
| 15:45 | Frontend reviewed in Playwright on phone + laptop against the live API (all screens, calibration, browser upload to S3); backend fixes for failed-job progress, Transcribe errors, servings, duplicate keys; docs/MUKUNDH-TODO.md + prompts/PROMPT-mukundh-2.md; app hosted on S3 website | Waiting for AWS verification and the demo clip | Transcribe, Bedrock, CloudFront still blocked | Real clip run + prompt tuning + export to demo/seed |
| 16:00 | docs/DESIGN-SYSTEM.md + docs/LANDING-PAGE.md (restyle spec), docs/RESEARCH.md (21 checked sources, eval plan, limitations), README technical notes, 5 low-risk feature proposals in IMPROVEMENTS.md, prompts/PROMPT-mukundh-3.md (file ownership); deck in progress | Mukundh: must-fixes, then restyle + landing page | Transcribe, Bedrock, CloudFront still blocked (watcher polls every 2 min) | Deck; real clip the moment AWS opens |
ApiBase: https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com (ap-south-1, stack `andaaz`)
WebUrl: http://andaaz-webbucket-222bhsvchgzq.s3-website.ap-south-1.amazonaws.com (S3 website hosting; switches to CloudFront HTTPS once AWS verifies the account)
