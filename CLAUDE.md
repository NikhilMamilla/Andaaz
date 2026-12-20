# Andaaz: standing rules for every Claude Code session in this folder

Project: Andaaz, a team entry for the AWS x WeMakeDevs Winter Hacks. Read `contracts/SPEC.md` first (the single source of truth), then your own prompt in `prompts/`. Deadline: submission 22:30 IST, Dec 20 2026 (hard stop 23:30, event closes midnight IST). Feature freeze 19:30 IST.

Team: Nikhil Mamilla (GitHub NikhilMamilla) owns contracts, infra, backend, README. Mukundh Dubasi owns frontend and leads demo.

## 1. No Claude attribution, anywhere
- Never add `Co-Authored-By: Claude`, "Generated with Claude Code", the Claude-Session line, or any similar trailer or footer to commits, PRs, issues, code comments or files.
- Commits are authored only by Nikhil Mamilla or Mukundh Dubasi. Before the first commit run `git config user.name "<your human's name>"` and `git config user.email "<their GitHub email or noreply address>"`. Nikhil's noreply address is `168348085+NikhilMamilla@users.noreply.github.com`.
- FIRST ACTION of every new session: if `.claude/settings.json` does not exist, create it by copying `claude-settings.json` from the project root (it sets `includeCoAuthoredBy: false` and empty commit/PR attribution). Commit it. Never remove it.
- The README must still carry an honest "AI tools used" section (the hackathon requires it). That is the one place AI use is named.

## 2. Speed
- Anything slow (sam build/deploy, npm install, builds, test runs, Transcribe/Bedrock waits) runs in the background (`run_in_background`); keep working on the next task while it runs, and check back when it finishes. Never sit waiting.
- Work autonomously. Ask the human only for things only a human can do (AWS login or console clicks, Bedrock model access, filming, GitHub login).
- Cut scope from the bottom of the SPEC priority list rather than miss the deadline. A working core beats many half-working features.

## 3. Think critically
- Do not blindly follow the plan. If you see a better idea or approach that clearly helps the judging criteria (idea/impact, built on AWS, design/usability, execution, demo video), say so in a short entry in `IMPROVEMENTS.md` (what, why, cost in time) and adopt it if it clearly helps and fits the time. If it changes the API contract, edit SPEC.md and tell the human the exact diff for the teammate.
- Verify before claiming done: run it, hit the real endpoint, look at the screen.

## 4. Git rules (disqualification risk)
- The repo history must start after Dec 17 2026 8AM IST. Fresh `git init`, no pre-existing code, no copied old projects, never backdate commits, never rewrite pushed history.
- Small, frequent commits (every working increment, at least every 20-30 minutes) with plain-English messages. `git pull --rebase` before every `git push`, push to `main`.
- Only edit your own folders (see SPEC repo layout). Need a change in the other person's folder? Tell your human to relay it.
- Never commit secrets, AWS keys, `.env` files or personal data. Third-party libraries and assets need credit and a permissive license.

## 5. Models and effort (for the humans)
- Best default: Opus 5.5 (`claude-opus-5-5`) at high effort for hard work (backend, infra, prompt quality). Sonnet 5.5 (`claude-sonnet-5-5`) at high effort for frontend.
- Medium effort fallback for simple chores (renaming, copy edits, README polish, config tweaks): `/effort medium`, or switch to `/model claude-sonnet-5-5`.
- Start command: `claude --model claude-opus-5-5`, then type `/effort high`. Switch any time with `/model` and `/effort`.
