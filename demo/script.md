# Andaaz demo script (2:50)

Pre-seed 2-3 finished recipes first. Show the live pipeline for ~20s, then cut to a completed run.

| Time | On screen | Voiceover |
|---|---|---|
| 0:00 | Elder cooking, "thoda sa" moment | "Every family has a recipe nobody wrote down." |
| 0:15 | Home page, tap Add a recipe | "Andaaz turns a cooking video into a recipe." |
| 0:30 | Pick video, frame strip fills, S3 upload bar | "Frames are picked in the browser; the video goes straight to Amazon S3." |
| 0:50 | Behind the scenes timeline (live ~20s) | "Step Functions runs Transcribe, then Bedrock reads the transcript and frames." |
| 1:15 | Cut to finished recipe, tap an ingredient | "Every ingredient and step jumps to the exact moment in the video." |
| 1:45 | Tap "Measure it" on thoda sa, pour into spoon, pick 1/4 tsp | "Measure Ammamma's thoda sa once..." |
| 2:15 | Number changes, open second recipe | "...and every recipe she makes is calibrated. This is the Andaaz Dictionary." |
| 2:35 | AWS Console tabs | "All of it on AWS, defined in one SAM template." |

## AWS Console tab order
1. Step Functions execution graph  2. Transcribe job  3. Bedrock model/invocation  4. DynamoDB items  5. S3 objects  6. CloudFront distribution

Record 1080p, clean browser profile, burn in English captions, export MP4, upload Unlisted/Public, check signed out in a private window.
