# Andaaz demo video: 2:50 shot-by-shot

Tagline: "Grandma doesn't measure. Andaaz does."
Rule: never depend on a live run. Every recipe shown was produced before recording. The live pipeline segment is ~20 s of a fresh run, then cut to the finished one.

## Before recording (checklist)
- [ ] Fresh run on the real cooking clip finished 10-15 min before; its recipe open in a tab.
- [ ] Seeded Ariselu (reddy-family) and the new recipe both in the family book.
- [ ] The cook's "thoda sa" (or equivalent) is NOT calibrated yet, so the climax is visible. Check the Dictionary page is empty for that cook.
- [ ] Chrome clean profile, 1920x1080, zoom 110-125%, notifications off, bookmarks bar hidden. Phone clip of the measuring spoon ready.
- [ ] AWS console tabs open in the order in `demo/aws-console-tabs.md`, region ap-south-1.

## Script (final screens, 2:50)

| Time | Screen | Voice-over (English; captions burned in) |
|---|---|---|
| 0:00-0:15 | Real footage: grandmother cooking, pours "thoda sa" salt. Caption shows her words and translation. | "Every Sankranti my grandmother makes this. Ask her how much salt and she says: thoda sa. A little. She has never measured anything." |
| 0:15-0:25 | Landing hero (dark, wordmark "Andaaz."), slow scroll to the three Telugu / Hindi / Tamil quotes and the "0 g" block. | "Every family has a recipe nobody wrote down. Andaaz turns a cooking video into a recipe." |
| 0:25-0:40 | Tap "Add a recipe from video". Pick the clip, enter the cook, language. The frame strip fills; the upload bar fills. | "The browser picks a frame every five seconds. The video goes straight to Amazon S3." |
| 0:40-1:00 | "Behind the scenes" (live, about 20 s): service strip lights up, timeline rows appear, orange "elapsed" timer on the live step. If AWS is still blocked, play the screen recording of an earlier successful run instead. | "AWS Step Functions runs the pipeline. Amazon Transcribe listens in Telugu. Amazon Bedrock reads the transcript and the frames together. Every row is a real event from AWS." |
| 1:00-1:10 | Cut to the finished recipe: summary line "8 ingredients, 7 steps, all linked to the video, 2 to measure". Scroll the ingredients: confidence squares, vague phrase tags. | "Where she was vague, Andaaz says so: ranges, not made-up numbers, with her own words kept." |
| 1:10-1:35 | Tap an ingredient, then step 4 and 6: the video stays pinned at the top and jumps to the moment; the tapped row gets an orange rule. Open the transcript; tap a line. | "Tap anything and the video jumps to the exact moment she said it. Her cues, like 'soft ball when dropped in water', are kept." |
| 1:35-2:05 | Climax. Tap "Measure it" on "ఒక గిన్నె" (or thoda sa). Cut to the phone clip: she pours into a measuring spoon, it reads a quarter teaspoon. Pick ¼ tsp, Save. The range is struck through, the new value appears, toast "updated in all their recipes". | "So we ask her to pour her thoda sa into a spoon, once. A quarter teaspoon." |
| 2:05-2:20 | Tap the cook's name: the Dictionary page lists the phrase, then open her second recipe where the same phrase is already calibrated. | "That is her Andaaz Dictionary. Every recipe she makes now uses her real measure." |
| 2:20-2:50 | AWS console tabs, about 4 s each, order in `demo/aws-console-tabs.md`: Step Functions graph, Transcribe job, Bedrock, DynamoDB calibration item, CloudFormation. End on `demo/architecture.png` and the live URL. | "S3, API Gateway and Lambda, Step Functions, Transcribe, Bedrock, DynamoDB, all in one SAM template. Andaaz: grandma doesn't measure. Andaaz does." |

Do NOT save a calibration on Ammamma's live recipe before filming; the climax needs the "before" state. If it was already saved, ask Nikhil to clear it.

## Recording and export
- Screen record at 1080p (OBS or Win+G), record the voice-over separately in a quiet room, mix afterwards.
- Burn in English captions; keep the Telugu/Hindi original words on screen for the first scene.
- Keep it under 3:00. Export MP4 (H.264, 1080p). Upload to YouTube as Unlisted (or as the event requires), then open the link in a private window signed out and confirm it plays.
- Put the link in the README, `docs/WRITEUP.md` and the submission form.

## If something breaks on the day
- Pipeline slow or failing: show the live segment from a screen recording of an earlier successful run.
- Calibration endpoint failing: record the Dictionary page and recipe from a prior successful take; do not retry live.
