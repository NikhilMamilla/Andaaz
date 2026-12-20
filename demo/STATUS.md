# Frontend status (Mukundh's session)

Done: Vite + React + TS app in /frontend with mock mode (`VITE_USE_MOCK=true`, default when `VITE_API_BASE` is empty).
Screens: Home/family book + How it works, New recipe (frame extraction, S3 upload progress), Behind the scenes (polls every 2s), Recipe (video seek, servings scaler, kitchen mode, print card, transcript), "Measure it" sheet, Dictionary page.
In progress: real-API integration (waiting for ApiBase), demo/script.md.
Blocked: no ApiBase yet; demo footage must be filmed by a human.
Next: set `.env.production` with ApiBase, test with the real clip, `npm run build`, tell Nikhil for `make deploy-web`.
Note: uses HashRouter so S3/CloudFront needs no rewrite rules.
