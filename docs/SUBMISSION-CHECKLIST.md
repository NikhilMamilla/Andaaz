# Submission checklist (submit by 22:30 IST, hard stop 23:30)

Owner in brackets. Tick in this file and commit.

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

## Demo video (Mukundh leads)
- [ ] Under the event's length limit; 1080p; captions or clear voice-over
- [ ] Opens with the grandmother clip and the problem in 15 seconds
- [ ] Shows upload -> live pipeline -> recipe -> tap to seek -> calibration climax ("thoda sa" becomes 1/4 tsp across recipes)
- [ ] ~20 s on AWS console tabs (see `demo/aws-console-tabs.md`): Step Functions graph, Transcribe job, Bedrock, DynamoDB calibration item
- [ ] Uploaded (YouTube unlisted or as the event requires) and the link works signed out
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
