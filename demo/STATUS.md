# Frontend status (Mukundh's session)

Done: new design system, landing page (8 sections), recipe page (sticky player, live transcript, grounding strip, share), calibration toast + 4 s strikethrough, pipeline timings, final screenshots (390 and 1440), architecture.png, demo script, README section.
Screens: Home/family book + How it works, New recipe (frame extraction, S3 upload progress), Behind the scenes (polls every 2s), Recipe (video seek, servings scaler, kitchen mode, print card, transcript), "Measure it" sheet, Dictionary page.
In progress: real-API integration (waiting for ApiBase), demo/script.md.
Blocked: no ApiBase yet; demo footage must be filmed by a human.
Next: deploy via make deploy-web; final phone test of upload -> recipe -> calibration.
Note: uses HashRouter so S3/CloudFront needs no rewrite rules.
