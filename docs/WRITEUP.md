# Andaaz: family recipes from the way elders actually cook

## Inspiration

Every Sankranti one of our grandmothers makes ariselu, and every year someone asks her for the recipe. The answer is always the same: "oka ginne bellam" (one bowl of jaggery), "konchem neellu" (a little water), "cook it till it forms a ball in water". Which bowl? How little? She has never measured anything, and the dish comes out right every time.

Winter is when families are together and when the festival dishes get made, so it is the one time of year you can actually watch these recipes happen. Plenty of families film a few minutes on a phone, and the video sits in a gallery and never becomes a recipe. When the cook is gone, the dish usually goes with her. We wanted to fix that with something a grandchild can use in five minutes.

## What it does

You film an elder cooking while she talks in Telugu, Hindi, Tamil or English, and upload the clip from a phone. A few minutes later Andaaz gives you a written recipe:

- Each ingredient and step links to the second in the video where it happened. Tap a step and the video jumps there and shows that frame.
- Vague amounts stay honest. "Oka ginne bellam" becomes "about 200-250 g, estimated", with her own words next to it, because the model judges the quantity from the bowl it can see in the frame. Amounts she states exactly are kept exactly.
- The sensory cues she cooks by ("until a drop forms a soft ball in water", "until it smells nutty") are kept as part of each step, since they are often the most useful part of a family recipe.

The feature we care most about is the Andaaz Dictionary. Ask her once to pour her "thoda sa" of salt into a measuring spoon and enter what it measured. From then on, every recipe she has recorded shows "1/4 tsp (calibrated for Ammamma)" wherever she said "thoda sa" about salt. Calibration is per cook, because one grandmother's "thoda sa" is another's "chutki".

Recipes collect into a family recipe book that everyone in the family can open with the family code.

## How we built it

Everything runs on AWS and is defined in one AWS SAM template.

1. The React app reads the video in the browser and extracts one frame every five seconds, so the backend never decodes video. It uploads the video directly to Amazon S3 with a presigned URL and sends the frames to the API.
2. Amazon API Gateway (HTTP API) and AWS Lambda (Python) handle jobs, recipes and calibrations, backed by Amazon DynamoDB.
3. An AWS Step Functions state machine runs the pipeline. It starts an Amazon Transcribe job (te-IN, hi-IN, ta-IN or en-IN, with word timestamps) through a direct SDK integration, polls it in a wait loop, then calls a Lambda that sends the timestamped transcript and up to 20 frames to Amazon Bedrock (Amazon Nova 2 Lite through the Converse API). The model returns the recipe through a forced tool call with a JSON schema. A second Lambda saves it to DynamoDB.
4. Every state also writes a progress event to DynamoDB. The app polls the job and shows a live "Behind the scenes" panel naming each AWS service as it works.
5. Calibrations are applied when a recipe is read, so one calibration changes every recipe by that cook without rewriting stored data.
6. The web app is served from S3 through Amazon CloudFront.

We do not take the model's output on trust. The Lambda checks units and ranges, rebuilds the human-readable quantity text itself, forces any vague phrase to "estimated, needs calibration", snaps every timestamp the model cites to a real transcript timestamp, and picks the nearest real frame for each step. If the output is broken, the Lambda sends the errors back to the model once and asks for a corrected tool call.

## Challenges

- Kitchen audio in Telugu is hard for speech recognition: pressure cookers, sizzling oil, three people talking. Sending the frames together with the transcript lets the model correct obvious mishearings using what it can see.
- Getting a model to stop inventing precision took prompt work and code. The prompt asks for ranges and the cook's exact words, and the validation code enforces the rules the prompt can only request.
- Our AWS account was new, and AWS held Bedrock, Transcribe and CloudFront for account verification on submission day. We made CloudFront an optional part of the stack so everything else could deploy, and wrote a one-command script to move the whole stack to another account if needed.

## What we learned

Step Functions with direct SDK integrations made the pipeline easy to read: the execution graph shows Transcribe, Bedrock and DynamoDB as separate steps, and it doubles as an audit trail for every recipe. Structured output through tool use was more reliable than asking for JSON in plain text. Most of the reliability came from checking the model's output in code.

## What's next

- Read-aloud kitchen mode with Amazon Polly, so a grandchild can cook hands-free.
- Calibrating vessels ("her katori is 180 ml") as well as phrases.
- Private family books with Amazon Cognito sign-in.
- More languages: Kannada, Malayalam, Marathi, Bengali and Gujarati.

## Built with

Amazon S3, Amazon CloudFront, Amazon API Gateway, AWS Lambda, AWS Step Functions, Amazon Transcribe, Amazon Bedrock (Amazon Nova 2 Lite), Amazon DynamoDB, AWS SAM, React, TypeScript, Vite, Python.

## AI tools used

We used Claude Code (Anthropic's Claude models) as a coding assistant for the backend, infrastructure and documentation. Andaaz uses Amazon Bedrock at runtime.

## Links

- Repository: https://github.com/NikhilMamilla/Andaaz
- Live app: (CloudFront URL)
- Demo video: (link)
