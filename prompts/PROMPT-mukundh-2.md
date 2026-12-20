# Mukundh session, round 2 (from Nikhil, 20 Dec ~15:35 IST)

Paste everything below into Mukundh's Claude Code session.

---

Update from Nikhil's backend session. Act on this now, in order, autonomously. Commit small and often (author Mukundh), `git pull --rebase` before every push, no Claude co-author or attribution lines. Only edit /frontend and /demo (plus the "Using the app" README section). Run slow things in the background.

## 0. Pull first
`git pull --rebase`. You were missing `docs/MUKUNDH-TODO.md` because it was pushed at 15:29, two minutes after your last commit. It exists now. Read it fully: it is the result of Nikhil's session testing your production build in Playwright against the live API, at 390 px and 1440 px, on every screen. Also read `demo/aws-console-tabs.md` and `docs/SUBMISSION-CHECKLIST.md`.

## 1. Tell Mukundh (the human) to start filming NOW
Yes, filming should start now. It is the critical path: the backend cannot test or tune recipe quality without a real clip, and the demo video depends on it. Tell him exactly this:
- Film 2 to 3 minutes (hard limit 4 min, 150 MB) of an elder (or a family member) cooking one winter or festive dish, speaking naturally in Telugu or Hindi, using vague measures ("thoda sa", "konchem", "oka ginne", "chutki").
- Phone held steady or propped, good light, the cook's voice clear (no TV or loud mixer in the background), vessels visible (katori, steel glass, spoon).
- End with the cook pouring her "thoda sa" of salt or sugar into a measuring spoon on camera. That is the demo climax.
- Record as **MP4**. On iPhone set Settings > Camera > Formats > Most Compatible first (.mov/HEVC is rejected by the app and by Amazon Transcribe). On Android, the default MP4 is fine.
- Record 2 takes if possible. Send the file to Nikhil (path or Drive link) as soon as it exists, and keep the original for the demo video.

## 2. Fix the items in docs/MUKUNDH-TODO.md, in its order
The three "must fix before recording" items matter most for the design and usability score:
1. `styles.css` line 82: `html,body{overflow-x:hidden}` becomes `html,body{overflow-x:clip}`. This makes the already sticky video player actually stick, so tapping an ingredient or step visibly jumps the video. Without it the video is 2,000 to 3,000 px off screen when you tap. Verified in the browser on phone and laptop sizes with no horizontal overflow. On phones, also hide the "Tap any ingredient or step…" hint so the sticky player is shorter.
2. First visit: in real-API mode a judge lands on an empty family-code form. Add a one-tap "See an example: the Reddy family book" (sets `reddy-family`), or default to `reddy-family` when nothing is stored. The sample Ariselu recipe is already seeded there, and real runs will be added to the same family.
3. Calibration climax: a toast after saving (`Ammamma's "ఒక గిన్నె" = 220 g · updated in all her recipes`), the old to new strikethrough held for about 4 s, and remove the duplicate "calibrated for Ammamma" (the API's `quantity.display` already includes it, so drop the green pill or strip the suffix, not both).

Then items 4 to 10 (live elapsed timer while Transcribe runs, compact ingredient rows on phones, hide broken frame images, no italics on Telugu/Hindi/Tamil quotes, Calibrate sheet language and sticky Save button, fractions on the Dictionary page, a better missing-recipe error).

## 3. Verify like a judge after each fix
- `VITE_API_BASE=https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com npm run build && npx vite preview`, then check on a phone-sized viewport (390×780) and at 1440×900 (use the playwright-cli or webapp-testing skill if available): family book, recipe `#/recipes/r_705e5d8822`, tap step 6 (the video must stay visible), Measure it on jaggery, the Dictionary page `#/cooks/c_4f16957231`.
- **After testing calibration, delete it again** so the demo starts fresh. Ask Nikhil's session to remove the `CAL#` item, or leave a note; there is no delete endpoint.
- Zero console errors except deliberate 404 tests.

## 4. Facts you need
- ApiBase: `https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com` (region ap-south-1). Put it in `frontend/.env.production` as `VITE_API_BASE=...`.
- AWS has the new account on hold: Transcribe, Bedrock and CloudFront are blocked until AWS verifies it (usually within 2 hours of 14:15). Upload works right up to the pipeline, which then fails with "Amazon Transcribe could not understand the audio". That is expected for now, not a frontend bug. Nikhil's session is watching and will run the real clip as soon as access opens.
- Hosting: until CloudFront is allowed, the app is served from S3 static website hosting (an HTTP URL, coming from Nikhil shortly). Once your fixes are in, run `npm run build` and tell Nikhil "dist ready"; his session uploads it (`make deploy-web`).
- Pipeline event names are `CreateJob`, `StartTranscriptionJob`, `BuildRecipe`, `SaveRecipe`, `Succeed`, `Failed`. Status values are as in SPEC.
- Nullable recipe fields: `vaguePhrase`, `originalQuote`, `heat`, `sensoryCue`, `durationMin`, `frameUrl`, `season`, `titleLocal`, `localName`.

## 5. Deadlines (IST)
Feature freeze 19:30 · rehearse the script 20:30 · record 21:00 · submit by 22:30 (hard stop 23:30).

## 6. Report back to Mukundh in 5 lines
Done, in progress, blocked, next, and whether the clip has been sent to Nikhil.
