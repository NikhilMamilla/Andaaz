# Mukundh, final round: everything left on the frontend and demo (paste into your Claude Code)

You are working on Andaaz with Mukundh Dubasi (frontend + demo lead). Nikhil's session owns contracts, backend, infra, docs, README and the deck. This is the complete list of what is left on Mukundh's side today. Feature freeze 19:30 IST; submission 22:30 IST.

## 0. Before anything
- `git pull --rebase` before you start and before every push. Push to `main` in small commits with plain-English messages, at least every 30 minutes.
- Read, in this order: `contracts/SPEC.md`, `docs/DESIGN-SYSTEM.md`, `docs/LANDING-PAGE.md`, `docs/MUKUNDH-TODO.md`, the section "Proposed: low-risk features" at the end of `IMPROVEMENTS.md`, `demo/script.md`, `docs/SUBMISSION-CHECKLIST.md`.

Rules (breaking these can disqualify the team):
- No Claude attribution anywhere: no `Co-Authored-By: Claude`, no "Generated with Claude Code", no Claude-Session line, in commits, code comments or files. `.claude/settings.json` (already in the repo) turns this off; keep it.
- Commits are authored only by Mukundh: check `git config user.name` and `git config user.email` show his name and his GitHub email before committing.
- Never force-push, rebase or amend pushed commits, or backdate anything.
- Never commit secrets, AWS keys, `.env` files or personal data. `.env*` files are gitignored; keep it that way.
- Only edit the paths in section 2.

## 1. You (Claude Code) vs Mukundh (human)
You do all frontend, landing page, UI polish, screenshots and `demo/script.md` work. Do not ask Mukundh to do any of it by hand. Mukundh himself only:
1. **Now:** films the 2-3 min cooking clip (MP4, Telugu or Hindi, clear audio, ends with the "thoda sa" pour into a measuring spoon) and sends it to Nikhil. This does not wait for your work.
2. **After Nikhil says "ready to deploy" (target 19:30):** records the demo video following `demo/script.md` and `demo/aws-console-tabs.md`, uploads it to YouTube (Unlisted or Public), checks it plays signed out, and sends Nikhil the link.
3. Reviews your pushes.

## 2. Who edits what
| Path | Owner | You |
|---|---|---|
| `frontend/**` | Mukundh | edit freely |
| `demo/script.md`, `demo/screenshots/`, `demo/architecture.png` | Mukundh | edit freely |
| `README.md` section "Using the app" only | Mukundh | edit that section only |
| `docs/**`, `prompts/**`, rest of `README.md`, `IMPROVEMENTS.md` | Nikhil | do not edit; send changes to Nikhil |
| `backend/**`, `infra/**`, `contracts/**`, `demo/seed/**` | Nikhil | do not edit |

Need an API change or a doc fix? Give Mukundh the exact diff to send to Nikhil; do not make it.

## 3. Order of work (stop new features at 19:30 wherever you are)
1. **Must-fix items 1 to 3 in `docs/MUKUNDH-TODO.md`:** sticky player (`html,body{overflow-x:clip}`), the "Open the Reddy family book" button, the calibration climax (toast + 4 s strikethrough, no duplicate "calibrated" text). These matter more than any restyle. Push.
2. **Palette and fonts:** paste the `:root` block from `docs/DESIGN-SYSTEM.md` §1 (it maps the existing `--red`, `--saffron`, `--cream` variables, so most of the restyle is one change). Add JetBrains Mono and Noto Sans Devanagari/Tamil to the font link. No red or green left anywhere; corners 2px; no shadows or emoji in UI chrome; small orange text uses `--orange-ink`. Push.
3. **Landing page** on `/#/` following `docs/LANDING-PAGE.md` sections 1 to 8. The family book becomes section 6. Architecture figure in HTML/CSS. Push.
4. **Recipe page components** per `docs/DESIGN-SYSTEM.md` §4: hairline rows, mono timestamps, numbered steps, charcoal "calibrated" tag, sticky player with the tapped row marked. Push.
5. **Should-fix items 4 to 10 in `docs/MUKUNDH-TODO.md`** (live elapsed timer on the running step, shorter ingredient rows on phones, hide broken frame images, no italic Indic text, Calibrate sheet uses the recipe language and a sticky Save row, `¼ tsp` on the Dictionary page, "Back to family book" on a missing recipe). Push.
6. **IMPROVEMENTS proposals 1 to 4** if time remains: grounding summary strip, live transcript with tap-to-seek, pipeline timings, share button. Frontend only; the API already returns every field. Push.

## 4. After the freeze (19:30 to 21:00), no new features
- **Screenshots:** replace `demo/screenshots/` with the final look at 1440px and 390px: landing hero, family book, recipe page with video, calibration moment, Behind the scenes, Dictionary. Use playwright against a local `vite preview` built with the live API URL.
- **`demo/architecture.png`:** re-export in the new palette (same content as the landing page figure: Browser, S3, API Gateway + Lambda, Step Functions, Transcribe + Bedrock, DynamoDB).
- **`demo/script.md`:** update every beat to the final screens and labels so Mukundh can record without guessing. Keep it at or under 2:50, with the calibration climax and about 20 s of AWS console tabs at the end. Never depend on a live run: the recipe shown is the seeded one, or the real clip once Nikhil seeds it.
- **README "Using the app":** final wording, matching the final screens.
- Bug fixes only after 19:30, each tested on phone width before pushing.

## 5. Checks before each push
- `npm run build` passes with no TypeScript errors.
- Test against the live API (`VITE_API_BASE=https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com`), not only mock mode: landing, `reddy-family` book, recipe `r_705e5d8822`, Dictionary page, `/new` upload, a failed job page (for example `/#/jobs/j_dea7a10e1d`).
- Calibration: the API has no delete, so do NOT save a calibration on Ammamma's live recipe (it would spoil the demo's before/after). Test saving in mock mode; on the live API, open the sheet but cancel. If one gets saved by mistake, tell Nikhil and he clears it.
- Phone 390px and desktop 1440px: no horizontal scroll, sticky video stays at the top after tapping a step, Telugu renders in Noto Sans Telugu, at most 3 orange elements per screen.
- When the last frontend push is in (by 19:30), Mukundh tells Nikhil "frontend ready". Nikhil builds and uploads `frontend/dist`, checks it, and replies "ready to deploy", which is Mukundh's cue to record. The app URL stays http://andaaz-webbucket-222bhsvchgzq.s3-website.ap-south-1.amazonaws.com (it becomes an HTTPS CloudFront URL once AWS verifies the account).

## 6. Backend status (so you do not wait on it)
- Transcribe and Bedrock are blocked until AWS verifies the account (support case open). New uploads fail at the Transcribe step; the job page now shows "AWS has not enabled speech or AI for this account yet..." from the API's `error` field. That is expected; design and record against the seeded `reddy-family` recipe.
- When the real clip runs, Nikhil seeds it into `reddy-family`; your pages need no change.
- The team deck (`docs/deck/`) uses screenshots of the current app; Nikhil retakes them after your restyle, so you do not need to touch it.
