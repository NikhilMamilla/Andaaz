# AWS console tabs for the demo video

Goal: about 20 seconds of the video proves Andaaz really runs on AWS. Open these tabs **before** recording, in this order, logged in, region **Asia Pacific (Mumbai) ap-south-1**. If plan B moved the stack to another account or region, swap the account id and region in the links (all names stay the same: stack `andaaz`, table `andaaz`, state machine `andaaz-pipeline`).

## Before recording
- [ ] Do one fresh run on the demo clip 10-15 minutes before recording, so every tab below shows today's data. Its job id is in the app URL / network tab.
- [ ] Browser zoom 125%, close other tabs, mute notifications, light theme for readability.
- [ ] The account id appears in ARNs. It is not a secret, but crop it if you prefer.
- [ ] Keep the app open on the phone or a second window, on the finished recipe of the fresh run.

## Tabs, in the order to show them

| # | Tab | Link | What to show (3-5 s each) |
|---|---|---|---|
| 1 | **Step Functions execution** (hero shot) | https://ap-south-1.console.aws.amazon.com/states/home?region=ap-south-1#/statemachines/view/arn:aws:states:ap-south-1:489535875665:stateMachine:andaaz-pipeline | Open the latest execution, "Graph view": all states green, the Transcribe wait/poll loop, Bedrock build, DynamoDB save. Click `BuildRecipe` to show its input/output for a second. |
| 2 | **Amazon Transcribe jobs** | https://ap-south-1.console.aws.amazon.com/transcribe/home?region=ap-south-1#jobs | The `andaaz-j_...` job, language Telugu/Hindi, status Complete. |
| 3 | **Amazon Bedrock** | https://ap-south-1.console.aws.amazon.com/bedrock/home?region=ap-south-1#/model-catalog | Amazon Nova 2 Lite in the catalog (the model that reads transcript + frames). |
| 4 | **DynamoDB items** | https://ap-south-1.console.aws.amazon.com/dynamodbv2/home?region=ap-south-1#item-explorer?table=andaaz | Filter pk = `COOK#...` to show the cook's `CAL#` item: the Andaaz Dictionary entry ("thoda sa" -> 1/4 tsp). Optionally the `JOB#` item with its events list. |
| 5 | **S3 media bucket** | https://s3.console.aws.amazon.com/s3/buckets?region=ap-south-1 (bucket `andaaz-mediabucket-...`) | `frames/<jobId>/` with the JPEGs the browser extracted, `transcripts/` with the Transcribe JSON. |
| 6 | **CloudFormation stack** | https://ap-south-1.console.aws.amazon.com/cloudformation/home?region=ap-south-1#/stacks | Stack `andaaz`, Resources tab: everything from one SAM template. |
| 7 | **Lambda functions** (optional) | https://ap-south-1.console.aws.amazon.com/lambda/home?region=ap-south-1#/functions?fo=and&o0=%3A&v0=andaaz | The three functions: API, BuildRecipe, SaveRecipe. |
| 8 | **CloudFront** (only if the account is verified by then) | https://us-east-1.console.aws.amazon.com/cloudfront/v4/home#/distributions | The distribution serving the app URL. |

## Suggested voice-over for this segment
"Under the hood: the phone uploads straight to Amazon S3. AWS Step Functions runs the pipeline. Amazon Transcribe listens in Telugu, Amazon Bedrock with Nova reads the transcript and the video frames together and writes the recipe, and DynamoDB keeps the family book and each cook's Andaaz Dictionary. All of it is one SAM template."
