# Mukundh, round 3: restyle and landing page (paste into your Claude Code)

You are working on Andaaz with Mukundh Dubasi (frontend + demo lead). Nikhil's session owns contracts, backend, infra, docs and the deck. This round adds a new visual system and a landing page. Feature freeze is 19:30 IST; submission is 22:30.

## 0. First, every time
- `git pull --rebase` before you start and before every push. Push to `main`, small commits with plain-English messages.

Rules (breaking these can disqualify the team):
- No Claude attribution anywhere: no `Co-Authored-By: Claude`, no "Generated with Claude Code", no Claude-Session line, in commits, code comments or files. `.claude/settings.json` (already in the repo) turns this off; keep it.
- Commits are authored only by Mukundh: check `git config user.name` and `git config user.email` show his name and his GitHub email before committing.
- Never force-push, rebase pushed commits, amend pushed commits or backdate anything.
- Never commit secrets, AWS keys, `.env` files or personal data. `.env*` files are gitignored; keep it that way (Nikhil builds with the API URL set at deploy time).
- Only edit the paths in section 2.
- Read, in this order: `contracts/SPEC.md` (unchanged), `docs/DESIGN-SYSTEM.md`, `docs/LANDING-PAGE.md`, `docs/MUKUNDH-TODO.md`, and the section "Proposed: low-risk features" at the end of `IMPROVEMENTS.md`.

## 1. You (Claude Code) vs Mukundh (human)
You do all the frontend, landing page, UI polish and `demo/script.md` work. Do not ask Mukundh to do any of it by hand. Mukundh himself only:
1. **Now:** films the 2-3 min cooking clip (MP4, Telugu or Hindi, clear audio, ends with the "thoda sa" pour into a measuring spoon) and sends it to Nikhil. This does not wait for your work.
2. **After Nikhil says "ready to deploy" (target 19:30):** records the demo video following `demo/script.md` and `demo/aws-console-tabs.md`, uploads it to YouTube (Unlisted or Public), and sends Nikhil the link. So keep `demo/script.md` accurate to the final screens.
3. Reviews your pushes.

## 2. Who edits what (to avoid clashes)
| Path | Owner | You |
|---|---|---|
| `frontend/**` | Mukundh | edit freely |
| `demo/script.md`, `demo/screenshots/`, `demo/architecture.png` | Mukundh | edit freely |
| `docs/**`, `prompts/**`, `README.md`, `IMPROVEMENTS.md` | Nikhil | do not edit; send changes to Nikhil |
| `backend/**`, `infra/**`, `contracts/**`, `demo/seed/**` | Nikhil | do not edit |

Need an API change or a doc fix? Write it in a message to Nikhil (exact diff), do not make it. The exception: the "Using the app" section of `README.md` is yours, as before; touch only that section.

## 3. Order of work (stop at 19:30 wherever you are)
1. **Must-fix items 1 to 3 from `docs/MUKUNDH-TODO.md` first** (sticky player `html,body{overflow-x:clip}`, the "Open the Reddy family book" button, the calibration climax). They matter more than any restyle.
2. **Swap the palette and fonts** using the CSS block in `docs/DESIGN-SYSTEM.md` §1 (it maps your existing `--red`, `--saffron`, `--cream` variables, so most of the restyle is one `:root` change). Add JetBrains Mono and Noto Devanagari/Tamil to the font link. Remove red and green everywhere; corners to 2px; no shadows or emoji in UI chrome. Check orange-text contrast: small orange text uses `--orange-ink`.
3. **Landing page** on `/#/` following `docs/LANDING-PAGE.md`, sections 1 to 8. Keep the family book code; it becomes section 6. Build the architecture figure in HTML/CSS.
4. **Recipe page components** per `docs/DESIGN-SYSTEM.md` §4: hairline rows instead of cards, mono timestamps, numbered steps, charcoal "calibrated" tag.
5. If time remains, the IMPROVEMENTS proposals 1 to 4 (grounding strip, live transcript with tap-to-seek, pipeline timings, share button). All are frontend only and use fields the API already returns.

## 4. Checks before each push
- `npm run build` passes with no TypeScript errors.
- Test against the live API (`VITE_API_BASE=https://pm93mz7pfe.execute-api.ap-south-1.amazonaws.com`), not only mock mode: home, `reddy-family` book, recipe `r_705e5d8822`, calibrate and reset, Dictionary page, `/new` upload, a failed job page.
- Phone width 390px and desktop 1440px: no horizontal scroll, the sticky video stays at the top after tapping a step, Telugu renders in Noto Sans Telugu, at most 3 orange elements per screen.
- Then have Mukundh tell Nikhil "frontend ready" (final push by 19:30). Nikhil uploads `frontend/dist` to the S3 web bucket, checks it, and replies "ready to deploy", which is Mukundh's cue to record (the app URL stays http://andaaz-webbucket-222bhsvchgzq.s3-website.ap-south-1.amazonaws.com).

## 5. Status of the backend (so you do not wait on it)
- Transcribe and Bedrock are still blocked by AWS account verification, so new uploads fail at the Transcribe step with a friendly message. That is expected. Design and film against the seeded `reddy-family` recipe.
- When the real clip runs, Nikhil exports it to `demo/seed/` and seeds it; your pages need no change.
- Demo recording (not the cooking clip) waits for Nikhil's "ready to deploy", so the video shows the final look.
