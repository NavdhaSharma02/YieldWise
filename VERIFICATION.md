# Verification record

- Python environment used for recovery verification: scikit-learn 1.8.0, pandas 2.3.3, NumPy 2.3.5 (pandas 2.2.3 has no Python 3.14 wheel in this environment).
- `python -m unittest -v`: 11/11 pass (capacity, date horizon, deterministic results, dynamic response, rate bounds/static comparison, KPI invariants, invalid upload/settings, event scenarios, holdout, fixed/zero price tests).
- HTTP smoke: GET HTML, CSS, JS, CSV; POST demo and uploaded CSV + event; invalid input returns HTTP 400. Passed.
- JavaScript syntax checked with Node (`node --check static/app.js`).
- Fresh headless Chromium screenshots captured from the recovered source as full-page images using 1440×1000 and 390×844 viewports: `screenshots/dashboard-desktop.png` (1440×4514) and `screenshots/dashboard-mobile.png` (390×6202). Rendered desktop view showed four KPI cards and the demand chart; mobile view showed a single-column form with the sidebar hidden.
- Raw public dataset download: network failure (HTTP status 000); no external data copied. Bundled data generated deterministically and marked synthetic.
- HTTP checks: GET dashboard/CSS/JS/sample CSV returned 200; default forecast and event (2026-12-25) and sensitivity (0.9) scenarios returned 30 rows; sample CSV upload returned 200 with 30 recommendations and 1,071 history points; malformed CSV returned 400 with required-column validation. Default API rows, settings, metrics, importance and holdout match `data/demo_result.json` exactly with this runtime.
- Browser interactions via headless Chromium: 30 recommendations displayed; event date `2026-12-25` marked one row as an event; sensitivity `0.9` retained 30 recommendations; sample CSV upload rendered 30 recommendations and the history chart; malformed CSV showed the required-column validation; export downloaded `yieldwise-recommendations.csv`; reset restored the synthetic source, cleared event/file fields, restored sensitivity `.65`, and returned 30 recommendations. Reset initially failed because the button shadowed the form method; fixed and rechecked.
- Historical occupancy chart added using the existing SVG approach; API returned 1,071 historical points spanning the synthetic history.
- No production deployment or real hotel outcome validation.
