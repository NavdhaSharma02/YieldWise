# Yieldwise — AI-based hotel revenue optimization

Assignment 2 | Local working prototype | Decision support, not automatic rate publishing

## Run (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:8000. On Windows activate with `.venv\Scripts\activate` instead. Use Python 3.10+ and internet only for initial dependency installation. No API key, database, GPU, paid service or external runtime request is needed. The server is intentionally loopback-only. `PORT=8081 python server.py` changes the port on Linux/macOS.

## What the demo does

- Loads a reproducible 1,071-day synthetic history (100 rooms; 2024-01-01 to 2026-12-06), explicitly labeled synthetic.
- Uploads a daily hotel history CSV and validates counts, dates, rates and events.
- Trains a Random Forest regressor on occupancy fraction, forecasts 30 days at a reference rate and maps it to configured room capacity.
- Searches 121 evenly spaced candidate rates plus the static reference rate. A capacity-scaled, assumed price-response curve estimates room sales and revenue for each candidate.
- Shows modeled revenue, occupancy, ADR, RevPAR, daily inventory, recommended prices and rationale, a historical occupancy chart, chronological holdout MAE, weekday baseline, global feature importance and an actual-versus-predicted plot. Metric definitions are provided in the dashboard.
- Lets a manager set rate bounds, capacity, competitor rate, price sensitivity and specific event dates. Recommendations are exportable as CSV; no actual rate is changed.

## Data schema

One hotel, one aggregate room category, one row per day; positive prices in the same currency (UI assumes INR). Dates must be consecutive, unique, and in YYYY-MM-DD format; minimum 90 days. The last day in the uploaded history determines the next 30 forecast dates.

```csv
date,rooms_available,rooms_sold,room_rate,competitor_rate,event
2026-11-01,100,65,4000,4200,0
2026-11-02,100,54,4000,4100,0
```

Use `data/demo_history.csv` for a complete example. `room_rate` is the representative offered rate, not necessarily realized ADR. `event` is 0 or 1. Future competitor rate is constant by scenario; future event dates are supplied by the manager. The default uses no future events. Missing external data is not scraped or fabricated as real.

## Demo script (2–3 minutes)

1. Open the dashboard and explain the 100-room synthetic property. Point to forecast, availability and recommended rates.
2. Compare the static ₹4,000 rate against the recommended plan and explain that modeled revenue may improve even if occupancy falls.
3. Set event date to `2026-12-25` and rerun. Show the event-day explanation and changed price. Try price sensitivity `0.9` to demonstrate alternate assumptions and potentially lower rates.
4. Upload the bundled sample CSV; the upload is labeled user-supplied (the bundled file itself remains synthetic). Show the 30-day holdout MAE and comparison with weekday baseline.
5. Export the recommendation CSV. Emphasize that managers retain approval and actual revenue improvement requires a real-world experiment.

## Verification

```bash
python -m unittest -v
node --check static/app.js # optional, requires Node
```

11 unit tests pass in the current environment; `node --check static/app.js` passes. HTTP checks returned 200 for HTML/CSS/JS/sample CSV, the default 30-day forecast, event and sensitivity scenarios, and a sample CSV upload (30 recommendations and 1,071 history points); malformed CSV returned 400. The default API result matches the archived `data/demo_result.json` core fields exactly under the verification runtime. Headless Chromium rendered desktop (1440×1000) and mobile (390×844) layouts; fresh screenshots are in `screenshots/`. Browser interaction checks are recorded in VERIFICATION.md. No production deployment has been attempted.

## Files

- `engine.py`: validation, features, model training, chronological evaluation, optimization, metrics.
- `server.py`: loopback HTTP server and JSON forecast endpoint.
- `static/`: browser dashboard (HTML/CSS/JS, SVG charts, no build step).
- `data/demo_history.csv`: generated synthetic history. `data/demo_result.json`: actual default engine output.
- `test_engine.py`: regression tests.
- `RESEARCH_AND_DESIGN.md`: sources, business case, architecture, math, limits.
- `INTERVIEW_GUIDE.md`: interview explanation and questions.
- `AGENT_HANDOFF.md`: minimal coding agent prompt and acceptance checks.
