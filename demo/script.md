# Andaaz demo video: 2:50 shot-by-shot

Tagline: "Grandma doesn't measure. Andaaz does."
Rule: never depend on a live run. Every recipe shown was produced before recording. The live pipeline segment is ~20 s of a fresh run, then cut to the finished one.

## Before recording (checklist)
- [ ] Fresh run on the real cooking clip finished 10-15 min before; its recipe open in a tab.
- [ ] Seeded Ariselu (reddy-family) and the new recipe both in the family book.
- [ ] The cook's "thoda sa" (or equivalent) is NOT calibrated yet, so the climax is visible. Check the Dictionary page is empty for that cook.
- [ ] Chrome clean profile, 1920x1080, zoom 110-125%, notifications off, bookmarks bar hidden. Phone clip of the measuring spoon ready.
- [ ] AWS console tabs open in the order in `demo/aws-console-tabs.md`, region ap-south-1.

## Script

| Time | Screen | Voice-over (English; captions burned in) |
|---|---|---|
| 0:00-0:15 | Real footage: grandmother cooking, pours "thoda sa" salt. Caption shows her words and translation. | "Every Sankranti my grandmother makes this. Ask her how much salt and she says: thoda sa. A little. She has never measured anything." |
| 0:15-0:25 | Title card: Andaaz, "Grandma doesn't measure. Andaaz does." | "Every family has a recipe nobody wrote down. Andaaz turns a cooking video into a recipe." |
| 0:25-0:40 | App home on laptop, then tap "Add a recipe from video", pick the clip, type cook name and language. | "Pick the video, tell it who is cooking and the language. The browser picks a frame every five seconds." |
| 0:40-0:55 | Frame strip fills; upload bar fills. | "The video goes straight to Amazon S3." |
| 0:55-1:15 | Behind the scenes screen, live (about 20 s): timeline rows appear, service strip lights up Transcribe then Bedrock. | "AWS Step Functions runs the pipeline. Amazon Transcribe listens in Telugu. Amazon Bedrock reads the transcript and the frames together. Every step you see is a real event from AWS." |
| 1:15-1:25 | Cut to the finished recipe page. Scroll ingredients: confidence dots, "Andaaz: thoda sa" chips. | "A finished recipe. Where she was vague, Andaaz says so: ranges, not made-up numbers, with her own words kept." |
| 1:25-1:50 | Tap an ingredient: video jumps and frame appears. Tap a step: same. Show sensory cue badge. | "Tap anything and the video jumps to the exact moment she said it. Her cues, like 'until it forms a soft ball', are kept." |
| 1:50-2:20 | Climax. Tap "Measure it" on thoda sa. Cut to phone clip: pouring her thoda sa into a measuring spoon, it reads 1/4 tsp. Pick 1/4 tsp, Save. The number flips from a range to "1/4 tsp, calibrated for Ammamma". | "So we ask her to pour her thoda sa into a spoon, once. It is a quarter teaspoon." |
| 2:20-2:30 | Open the second recipe (or Dictionary page): the same phrase is already calibrated. | "That is her Andaaz Dictionary. Every recipe she makes now uses her real measure." |
| 2:30-2:50 | AWS console tabs, about 4 s each: Step Functions graph, Transcribe job, Bedrock, DynamoDB calibration item, CloudFormation stack. End on the architecture image (`demo/architecture.png`) and the live URL. | "Under the hood: S3, API Gateway and Lambda, Step Functions, Transcribe, Bedrock, DynamoDB, all in one SAM template. Andaaz: Grandma doesn't measure. Andaaz does." |

## Recording and export
- Screen record at 1080p (OBS or Win+G), record the voice-over separately in a quiet room, mix afterwards.
- Burn in English captions; keep the Telugu/Hindi original words on screen for the first scene.
- Keep it under 3:00. Export MP4 (H.264, 1080p). Upload to YouTube as Unlisted (or as the event requires), then open the link in a private window signed out and confirm it plays.
- Put the link in the README, `docs/WRITEUP.md` and the submission form.

## If something breaks on the day
- Pipeline slow or failing: show the live segment from a screen recording of an earlier successful run.
- Calibration endpoint failing: record the Dictionary page and recipe from a prior successful take; do not retry live.
