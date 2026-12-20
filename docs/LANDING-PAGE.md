# Andaaz landing page spec

Route: `/#/` (the current Home). Built with the tokens and components in `docs/DESIGN-SYSTEM.md`. Audience: a hackathon judge opening the link on a phone or laptop with no context. Goal: they understand Andaaz in 10 seconds and reach a real recipe in one tap.

Order: hero → problem → how it works → AWS architecture → Andaaz Dictionary → live demo (family book + upload) → team → footer. Each section starts with a mono editorial label (`01 — PROBLEM`). Keep the existing family-book code; it moves into section 6.

Copy below is final unless it clearly does not fit; keep it plain and specific.

## 1. Hero (charcoal background, full viewport height on desktop, ~85vh on phones)

Layout: 7/5 split on desktop, stacked on phones.
- Left: wordmark `Andaaz.` (Fraunces 800, `clamp(4rem, 14vw, 9rem)`, ivory, orange full stop). Under it the dictionary entry in JetBrains Mono, `--on-dark`:
  `an · daaz  /ən'daːz/  noun` then on the next line in Inter ivory: `the measure of a cook's hand; an estimate made by feel.`
- Right: headline (Fraunces 600, ivory, ~2.2rem): `Every family has a recipe nobody wrote down.` Body (Inter, `--on-dark`): `Film an elder cooking. Andaaz writes the recipe, ties every step to the moment in the video, and turns her "thoda sa" into a real measurement, once, for every recipe she makes.`
- Two buttons: accent `See a real family's recipe book` (orange fill, charcoal text, goes to section 6 with `reddy-family` opened) and secondary outline (ivory outline) `Add a recipe from video` (`/#/new`).
- Bottom of hero: a row of 4 mono stats separated by vertical `--dark-rule` hairlines: `4 LANGUAGES` · `EVERY STEP TIMESTAMPED` · `1 CALIBRATION PER WORD` · `9 AWS SERVICES`.

## 2. Problem (`01 — PROBLEM`)

Layout: "press clipping" on desktop: left 7 columns are three stacked quotes separated by hairlines; right 5 columns a charcoal block.
- Quotes (each: mono label with language, large Indic text in Noto 700, English gloss in Inter `--grey-text`):
  - `TELUGU` `ఒక గిన్నె బెల్లం` "one bowl of jaggery"
  - `HINDI` `थोड़ा सा नमक` "a little salt"
  - `TAMIL` `கொஞ்சம் தண்ணீர்` "a little water"
- Charcoal block: big Inter 700 ivory `0 g` (the `0` in orange) and below it: `grams written down in Ammamma's recipe. Which bowl? How little? She never measured, and the dish was right every time.`
- One line under the section (Inter, `--grey-text`): `Winter is when families gather and festival dishes get made, so it is the one time of year you can watch these recipes happen.`

## 3. How it works (`02 — HOW IT WORKS`)

Three columns (stacked on phones), each headed by an oversized numeral (Fraunces 800, 6rem; numeral 03 in orange), a bold title and two lines:
1. `Film` · `Record 2 to 3 minutes of her cooking and talking, in Telugu, Hindi, Tamil or English. Upload from your phone.`
2. `Read` · `Andaaz listens, looks at the frames, and writes the recipe. Every ingredient and step links to the second it happened.`
3. `Measure once` · `Pour her "thoda sa" into a spoon and enter what it measured. Every recipe she has recorded updates to her real amount.`
Under the columns, a real screenshot (or live mini-component) of a recipe row with the vague chip and the calibrated value, labelled `FIG. A — ONE INGREDIENT, GROUNDED TO 0:34`.

## 4. AWS architecture (`03 — ARCHITECTURE`)

The section judges score for "built on AWS". Desktop: a horizontal figure of 5 columns with thin charcoal arrows; phones: the same as a vertical list.
- `CLIENT` React app on Amazon S3 + CloudFront · frames extracted in the browser
- `INGEST` Amazon S3 (presigned upload) · Amazon API Gateway · AWS Lambda
- `ORCHESTRATE` AWS Step Functions (solid charcoal node, ivory text) · Transcribe wait/poll loop drawn as a dashed orange return arrow
- `UNDERSTAND` Amazon Transcribe (te-IN, hi-IN, ta-IN, en-IN, word timestamps) · Amazon Bedrock, Amazon Nova 2 Lite, Converse API with forced tool use. This column is framed with a 1.5px orange outline: it is the key step.
- `STORE` Amazon DynamoDB (jobs, recipes, family books, the Andaaz Dictionary) · calibrations applied at read time
Under the figure, a ruled 3-row table `WHAT THE CODE ENFORCES`: `Every cited time is snapped to a real transcript moment` / `Amounts stay ranges unless the cook stated them` / `Bad model output gets one corrected retry, or the job fails honestly`. Caption: `FIG. B — ONE AWS SAM TEMPLATE, ONE DEPLOY COMMAND`.
Build the figure in HTML/CSS (not an image) so it is crisp and responsive. `demo/architecture.png` can be the fallback on very small screens.

## 5. Andaaz Dictionary (`04 — ANDAAZ DICTIONARY`)

The differentiator; give it the most whitespace.
- Left: a dictionary entry styled like the hero: mono `thoda sa · थोड़ा सा  /phrase, Hindi/` then Inter `a little; Dadi's is exactly ¼ tsp of salt.`
- Right: a before/after pair separated by a vertical hairline: `BEFORE` `about ⅛ to ½ tsp` (estimated, Inter 700, `--grey-text`, struck through) and `AFTER` `¼ tsp` (Inter 700, 5rem, charcoal) with a charcoal tag `CALIBRATED FOR DADI`.
- One sentence below: `Calibrated once, per cook. Every recipe by the same cook that uses the same words updates automatically, because calibrations are applied when a recipe is read.`
- If time allows: an inline interactive demo (pick ¼ tsp and watch the number change), reusing the calibration sheet component with local state only.

## 6. Live demo (`05 — TRY IT`)

The existing family book, unchanged in behaviour:
- If no family code is stored, show two options side by side: accent button `Open the Reddy family book` (sets `reddy-family`) and the family-code form for your own family.
- Recipe grid: square-cornered thumbnails, title + local title, `by Ammamma`, season tag. Hairline under each card instead of a border box.
- `Add a recipe from video` primary button and the note `Max 4 minutes, MP4 or WebM. Processing takes 1 to 3 minutes.`
- `Behind the scenes` callout: one line plus a link to the most recent job, so judges can see the live pipeline panel.

## 7. Team (`06 — TEAM`)

Bottom credit row, 2 columns on desktop: bold name + grey role, mono GitHub handle.
- `Nikhil Mamilla` · contracts, infrastructure, backend · `@NikhilMamilla`
- `Mukundh Dubasi` · frontend, design, demo · `@Mukundh15`
Under it: links `GitHub repository` and `Demo video`.

## 8. Footer

Ivory, top hairline. Mono `BUILT ON AWS` followed by the service list. Right side: `Made for AWS x WeMakeDevs Winter Hacks, December 2026`.

## Acceptance checks

- At 390×780: the hero headline, wordmark and the orange button are visible without scrolling.
- One tap from the landing page reaches a real recipe (`reddy-family`).
- No more than 3 orange elements per viewport.
- Lighthouse accessibility ≥ 95; no text smaller than 15px except mono labels (12px).
- Everything works with the real API (`VITE_API_BASE`), not only in mock mode.
