# Submission checklist (submit by 22:30 IST, hard stop 23:30)

Owner in brackets. Tick in this file and commit.

## Who does what
- **Mukundh's Claude Code:** all of `frontend/` (landing page, restyle, UI polish, fixes), `demo/script.md`, `demo/architecture.png`, `demo/screenshots/`, and the README "Using the app" section. Items below marked [Mukundh] are this, unless marked [Mukundh, human].
- **Mukundh himself (human), only three things:**
  1. **Now:** film the 2-3 min cooking clip as MP4 (Telugu or Hindi, clear audio, phone close to the cook, ends with the "thoda sa" pour into a measuring spoon) and send it to Nikhil. This is the input for the real pipeline run; it is separate from the demo recording and does not wait for the final look.
  2. **After Nikhil says "ready to deploy" (target 19:30):** record the demo video following `demo/script.md` and `demo/aws-console-tabs.md`, upload it to YouTube as Unlisted or Public, and send Nikhil the link.
  3. Review his Claude Code's pushes (read the diff, open the app on a phone).
- **Nikhil (with his Claude Code):** contracts, backend, infra, docs, README (except "Using the app"), deploys of `frontend/dist`, the real clip run, the submission form.

## Must work (check signed out, on a phone, at ~21:30)
- [ ] App URL opens on a phone with no login (CloudFront URL if the account is verified; otherwise the plan B account's URL) [Mukundh]
- [ ] Upload a fresh short clip -> live "Behind the scenes" panel -> finished recipe, with no errors in the console [Mukundh]
- [ ] Tapping an ingredient or step seeks the video and shows its frame [Mukundh]
- [ ] Calibrate a vague phrase -> the number updates on every recipe by that cook [Nikhil + Mukundh]
- [ ] Family recipe book lists the seeded and new recipes [Mukundh]
- [ ] `bash backend/scripts/api_smoke.sh <ApiBase>` passes against the final stack [Nikhil]

## Repository
- [ ] Repo is public: https://github.com/NikhilMamilla/Andaaz [Nikhil]
- [ ] `git log --reverse --format='%ad %an %s' | head -3`: first commit is today (after Dec 17 2026), authors are only Nikhil and Mukundh, no `Co-Authored-By` or "Generated with" lines anywhere (`git log --format=%B | grep -i claude` returns nothing) [Nikhil]
- [ ] No secrets: `git grep -nE "AKIA|aws_secret|BEGIN .*PRIVATE"` returns nothing; no `.env` files committed [Nikhil]
- [ ] README: problem, what it does, architecture diagram, AWS services and why, deploy steps, "AI tools used", team, MIT license; live URL and demo video link filled in [Nikhil]
- [ ] `demo/architecture.png` exported from the README diagram [Mukundh]
- [ ] Mukundh's "Using the app" README section written [Mukundh]
- [ ] Remove dead code; `docs/STATUS.md` final entry [Nikhil]

## Cooking clip
- [ ] 2-3 min MP4, Telugu or Hindi, clear audio, ends with the "thoda sa" pour into a measuring spoon; sent to Nikhil [Mukundh, human, now]
- [ ] Run through the real pipeline, prompt tuned, exported to `demo/seed/` and seeded [Nikhil]

## Demo video (Mukundh, human; script by his Claude Code)
- [ ] Under the event's length limit; 1080p; captions or clear voice-over
- [ ] Opens with the grandmother clip and the problem in 15 seconds
- [ ] Shows upload -> live pipeline -> recipe -> tap to seek -> calibration climax ("thoda sa" becomes 1/4 tsp across recipes)
- [ ] ~20 s on AWS console tabs (see `demo/aws-console-tabs.md`): Step Functions graph, Transcribe job, Bedrock, DynamoDB calibration item
- [ ] Uploaded to YouTube as Unlisted or Public, link sent to Nikhil, and it plays signed out [Mukundh, human]
- [ ] Never depends on a live run: the recipe shown was produced before recording (exported with `backend/scripts/export_run.py`)

## Submission form
- [ ] Project name, tagline ("Grandma doesn't measure. Andaaz does."), description from `docs/WRITEUP.md`
- [ ] Repo link, live app link, demo video link
- [ ] AWS services list and "AI tools used" (Claude Code; Amazon Bedrock at runtime)
- [ ] Team members and roles
- [ ] Submitted before 22:30; screenshot of the confirmation saved

## After submitting
- [ ] Leave the stack running through judging (S3 media is kept 45 days)
- [ ] AWS budget alert set (Nikhil, human step)
