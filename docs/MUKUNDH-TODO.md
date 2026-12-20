# Mukundh: frontend fixes, ordered by judging impact

From Nikhil's session, 20 Dec ~15:30. I ran the production build against the live API (`VITE_API_BASE=https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com`) in Playwright, as a phone (390 px) and a laptop (1440 px), and went through every screen. The build and type check pass, with no console errors. Telugu renders well everywhere. Calibration works end to end against the real API, and so does the upload flow (frames extracted in the browser, PUT to S3, pipeline started).

Backend changes already made, so nothing to do on your side for these: event names now match your labels (`BuildRecipe`, `Succeed`); a failed job keeps its last `progressPct` instead of jumping to 100; failed Transcribe jobs get a specific message; `servings` is always a positive integer; `ingredientKey`s are unique within a recipe.

## Must fix before recording

1. **The video scrolls away, so tap-to-seek is invisible on camera.** `.player` is already `position: sticky`, but `html,body{overflow-x:hidden}` (styles.css line 82) makes `body` a scroll container, so sticky never engages. After tapping step 6, the video was 1,960 px (desktop) and 3,000 px (phone) above the screen. One-line fix, tested in the browser on both sizes, with no horizontal overflow:
   ```css
   html,body{overflow-x:clip}   /* was: overflow-x:hidden */
   ```
   Nice to have: hide the "Tap any ingredient or step…" hint on phones so the sticky player is shorter.

2. **A judge's first visit lands on an empty "family code" form.** In real-API mode `getFamily()` returns `''`, so the first screen asks for a code nobody knows. Add a one-tap button "See an example: the Reddy family book" that does `setFamily('reddy-family')`, or default to `reddy-family` when nothing is stored. The sample Ariselu recipe is already seeded there, and real runs will be added.

3. **Make the calibration climax obvious.** After saving: show a toast like `Ammamma's "ఒక గిన్నె" = 220 g · updated in all her recipes`, and keep the old to new strikethrough for about 4 s (it is 2.5 s now, too short on video). Also drop either the green "calibrated for Ammamma" pill or the text in the amount: the backend's `display` already says "220 g (calibrated for Ammamma)", so the card says it twice.

## Should fix

4. **"Behind the scenes" looks frozen while Transcribe runs.** Transcribe takes about 30 to 90 s and the job stays at 20% with no new events during that time. Show a live elapsed timer on the last event ("Amazon Transcribe · 0:42") and pulse the active service chip.
5. **Ingredient cards are tall on phones** (220 to 370 px each, so 8 ingredients fill about 2.5 screens). Put the name and amount on one line, make the quote smaller, and put the Andaaz chip and "Measure it" on one row.
6. **Broken frame images leave an empty beige box.** Hide the image on error: `onError={(e) => (e.currentTarget.style.display = 'none')}`. Presigned URLs expire after 6 h, so this will happen on old open tabs.
7. **Italic Telugu, Hindi and Tamil look odd** (the font is slanted artificially, and the quotes are everywhere): `q:lang(te),q:lang(hi),q:lang(ta){font-style:normal}`.
8. **Calibrate sheet:** the quote is hard-coded `lang="te"`, so pass the recipe language. On a 390×780 phone the Save button is below the fold, so make the action row sticky at the bottom of the sheet.

## Polish

9. The Dictionary page shows `0.25 tsp`; show `¼ tsp` (same fractions as the presets).
10. The missing-recipe error offers "Try again", which can never work; offer "Back to family book".
11. README "Using the app" section (placeholder heading is there) and `demo/architecture.png`.
12. Production build: `.env.production` with `VITE_API_BASE=https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com`. Tell Nikhil when `dist/` is ready; hosting is being set up while CloudFront waits on AWS account verification.

## Demo script notes (demo/script.md)
- Good flow. At 1:15, the sticky-video fix (item 1) is what makes "tap an ingredient" visible.
- At 0:50, record the live panel only if Transcribe and Bedrock are unblocked by then; otherwise use a pre-recorded run (Nikhil exports finished runs to `demo/seed/`).
- Console tabs: use `demo/aws-console-tabs.md` (links and what to show per tab). It drops CloudFront if the account is still unverified.
