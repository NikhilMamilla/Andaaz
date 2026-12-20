# Andaaz

**Grandma doesn't measure. Andaaz does.**

Every winter, families gather and the elders cook dishes that were never written down: Sankranti ariselu, Pongal, gajar halwa, sarson ka saag. Ask for the recipe and you get "thoda sa jaggery", "oka chinna kappu rice", "cook until it smells right". *Andaaz* is Hindi/Urdu for "estimate" or "by feel", and that feel is what a family loses when the cook is gone.

Andaaz turns a phone video of an elder cooking into a written recipe:

- Every ingredient and step links to the moment in the video it came from. Tap a step and the video jumps there and shows the frame.
- Vague measures stay ranges. "Oka ginne bellam" becomes "about 200-250 g, estimated", judged from the bowl in the frame, with the cook's own words kept beside it.
- The Andaaz Dictionary: ask the cook once to pour her "thoda sa" into a measuring spoon and enter what it measured. Every recipe she has recorded then shows her real measure wherever she said "thoda sa" about that ingredient.

Languages: Telugu, Hindi, Tamil, English (Indian).

> Live app: _WebUrl after deploy_ · Demo video: _link_

## How it works

```mermaid
flowchart LR
  U[Phone browser<br/>React app] -- presigned PUT --> S3[(Amazon S3<br/>video + frames)]
  U -- REST --> API[Amazon API Gateway<br/>HTTP API]
  API --> L[AWS Lambda<br/>API]
  L --> DB[(Amazon DynamoDB)]
  L -- StartExecution --> SF
  subgraph SF[AWS Step Functions pipeline]
    T1[StartTranscriptionJob] --> W[Wait] --> T2[GetTranscriptionJob] --> C{Done?}
    C -- no --> W
    C -- yes --> B[Lambda build_recipe] --> S[Lambda save_recipe]
  end
  T1 -. audio .-> TR[Amazon Transcribe]
  B -. transcript + frames .-> BR[Amazon Bedrock<br/>Converse API]
  S --> DB
  CF[Amazon CloudFront] --> WEB[(S3 web bucket)]
  U --- CF
```

1. The browser reads the video, pulls one frame every ~5 seconds (in the browser, so nothing heavy is uploaded twice), uploads the video straight to S3 with a presigned URL and sends the frames.
2. AWS Step Functions runs the pipeline. Every state writes a progress event to DynamoDB, which the app shows live on its "Behind the scenes" screen.
3. Amazon Transcribe transcribes the cook (te-IN, hi-IN, ta-IN, en-IN) with word-level timestamps.
4. Amazon Bedrock (Amazon Nova 2 Lite, Converse API, multimodal model, forced tool use for structured JSON) reads the timestamped transcript and the frames, and writes the recipe: ranges instead of invented numbers, the cook's original quote for each item, sensory cues ("until a drop forms a soft ball in water"), and a timestamp for every ingredient and step.
5. The backend checks the model's output: it validates units and ranges, snaps every cited time to a real transcript timestamp, marks vague phrases for calibration, picks the nearest video frame for each step, and retries once with the errors if the output is broken.
6. Recipes are stored in DynamoDB. Calibrations are applied when a recipe is read, so one calibration updates every recipe by that cook.

### AWS services and why

| Service | Used for |
|---|---|
| Amazon S3 | Videos, frames and transcripts (presigned uploads straight from the phone; lifecycle expiry); static hosting of the web app |
| Amazon CloudFront | HTTPS delivery of the React app with origin access control |
| Amazon API Gateway (HTTP API) | REST API with CORS and throttling |
| AWS Lambda (Python 3.12, arm64) | API, recipe building, saving |
| AWS Step Functions (Standard) | The pipeline, with direct SDK integrations for Transcribe and DynamoDB, retries and failure handling; its execution graph is the audit trail of every recipe |
| Amazon Transcribe | Speech to text in Telugu, Hindi, Tamil and Indian English with word timestamps |
| Amazon Bedrock | Multimodal recipe understanding from transcript + frames, structured output via tool use |
| Amazon DynamoDB | Jobs and their live progress, recipes, family recipe books, each cook's Andaaz Dictionary |
| AWS SAM / CloudFormation | The whole stack in one template, deployed with one command |

## Repository

```
contracts/  SPEC.md (product + API contract), openapi.yaml, sample-recipe.json
infra/      template.yaml (AWS SAM), statemachine.asl.json, samconfig.toml, Makefile
backend/    src/ (Lambda code, boto3 only), tests/, scripts/ (seed, export, API and Bedrock smoke tests)
frontend/   Vite + React + TypeScript app
demo/       demo script, seed data, screenshots, architecture
```

## Run and deploy

Prerequisites: AWS CLI and AWS SAM CLI, credentials for an AWS account, Amazon Bedrock model access for the chosen model.

```bash
cd infra
sam deploy -t template.yaml                     # or: make deploy
# choose the Bedrock model (any multimodal model with Converse + tool use):
sam deploy -t template.yaml --parameter-overrides ModelId=global.amazon.nova-2-lite-v1:0 BedrockRegion=ap-south-1
```

No `sam build` step: the Lambdas depend only on boto3, so SAM packages `backend/src` directly.

Frontend: set `VITE_API_BASE` to the `ApiBase` stack output, build, then `make deploy-web` (syncs `frontend/dist` to the web bucket and invalidates CloudFront).

CloudFront needs a verified AWS account, so it is off by default (`EnableCdn=false`). Turn it on with `make deploy OVERRIDES="EnableCdn=true"`.

Deploy to another account in one command (checks Transcribe and Bedrock access first, then deploys and seeds the family book): `bash infra/deploy-account.sh <aws-profile> [region]`.

Tests: `cd backend && python -m pytest -q` (unit tests) and `bash backend/scripts/api_smoke.sh <ApiBase>` (every API route against a deployed stack).

## AI tools used

We used Claude Code (Anthropic's Claude models) as a coding assistant for the backend, infrastructure and documentation during the hackathon. The product uses Amazon Bedrock at runtime. The idea, product decisions, testing with our own family's cooking videos and the demo are ours.

## Using the app

_(Mukundh: screens and features)_

## Team

- Nikhil Mamilla ([@NikhilMamilla](https://github.com/NikhilMamilla)): contracts, infrastructure, backend
- Mukundh Dubasi: frontend, demo

## License

MIT, see [LICENSE](LICENSE).
