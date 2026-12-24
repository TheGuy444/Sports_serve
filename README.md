# Sports_serve

GitHub Pages site for the daily football reports.

- `index.html` — landing page linking both reports
- `nfl/` — NFL weekly matchups
- `college/` — college bowl matchups

Each morning the reports are rebuilt and pushed here with
`python3 -I scripts/build.py NFL_HTML COLLEGE_HTML`.
