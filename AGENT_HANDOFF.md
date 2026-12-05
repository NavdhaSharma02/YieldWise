# Minimal agent handoff

The core prototype is already implemented. Do not redesign, introduce frameworks, or research again. Read README.md and RESEARCH_AND_DESIGN.md. Work in the existing extracted project.

1. Create a virtualenv; install requirements; run `python -m unittest -v`, `node --check static/app.js` (if Node installed), and `python server.py`.
2. In your local browser open http://127.0.0.1:8000. Verify initial dashboard loads 30 recommendations; all KPIs and chart labels are visible. Test event date 2026-12-25, sensitivity 0.9, sample CSV upload, invalid CSV, CSV export and reset. Verify mobile layout at 390px. Fix only concrete issues; preserve synthetic/assumption disclosures. Screenshot dashboard and daily recommendation table using actual browser output.
3. Verify the default output matches data/demo_result.json within minor floating point differences; no invented accuracy or revenue gains. Record actual test evidence and remaining blockers in a short TEST_REPORT.md.
4. If time permits, improve UI spacing and add a compact visual static-vs-dynamic revenue chart, without altering the forecast/optimizer. Do not add authentication, external APIs, databases, LLMs, deployment or new dependencies unless explicitly requested.
5. Return concise summary of files changed, verification, actual blockers, and run command. Stop after acceptance. No fake test or deployment claims.

## Optional real data extension (only if specifically requested)

Do not treat booking-level public data as daily unconstrained demand. See RESEARCH_AND_DESIGN.md. Use a real hotel-supplied daily CSV with known inventory, offered rates and competitor/event fields. Alternatively construct a documented booking-night aggregation and obtain missing covariates; clearly label assumed fields. Do not invent real competitor or inventory data.
