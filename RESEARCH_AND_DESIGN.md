# Research and design — Yieldwise

## Assignment choice

Assignment 2 has a compact, testable pipeline: structured data -> forecast -> pricing -> business metrics. Travel planning needs reliable cross-domain data and multi-constraint validation (TravelPlanner, ICML 2024). Shelf monitoring needs product localization and fine-grained identification; SKU-110K is single-class detection and does not provide specific SKU identities. A credible hotel demo is feasible on CPU without paid APIs.

## Market and problem

Hotel rooms are perishable inventory: an unsold room-night cannot be sold tomorrow. Static pricing ignores changing demand; very high prices can lower occupancy, while low prices can waste willingness to pay. Industry revenue-management systems already provide forecasting and dynamic pricing. CoStar defines occupancy as rooms sold / available rooms, ADR as room revenue / rooms sold, RevPAR as room revenue / available rooms. A 2026 RoomPriceGenie-commissioned survey of 450 decision-makers reports that local market activity, competitor rates, forecasts and historical performance commonly influence pricing; this is vendor-sponsored evidence, not an independent market-size estimate.

Existing products: IDeaS G3 RMS offers pricing, forecasting and availability decisions by room type and rate code; Duetto offers segment/channel/room-type pricing; RoomPriceGenie provides dynamic pricing and recommendation workflows. These are existing capabilities, not claimed inventions. Our prototype differentiates itself in scope: CSV-first offline operation, an explicit price-response assumption, transparent constraints, per-day rationale, chronological model evaluation, and static-policy counterfactual on a shared demand model. It targets a small independent hotel lacking an integrated RMS, not enterprise replacement.

Business users: independent hotels (low integration barrier and consistent rate review); resorts (seasonality and event scenarios); business hotels (weekday demand); small chains (repeatable decision process across properties, future work). Potential effects: RevPAR/revenue planning, less manual rate-setting, occupancy forecasting for housekeeping/staff planning. Revenue and occupancy can trade off; neither guaranteed to rise. Profit requires variable costs and distribution commissions, which are not modeled.

## Dataset research and provenance

António, Almeida & Nunes (2019), Hotel booking demand datasets, describes 119,390 booking records across two Portuguese hotels, with arrival dates July 2015–August 2017, lead time, cancellations, stay length, ADR, etc. It is not a ready-made daily capacity, offered price, competitor and event series. A booking is not necessarily a room-night. A real conversion would expand completed reservations across stay nights and aggregate them, separately obtain daily inventory and competitor/event inputs, and handle incomplete boundary dates, missing data and cancellations. Booking observations at capacity censor latent demand. Causal price sensitivity cannot be inferred merely from historical ADR and occupancy correlation. Raw CSV retrieval was attempted but network access in the build environment failed; the data is not bundled and no real-data benchmark is claimed. Download source below if needed. The implemented pipeline uses an explicitly synthetic daily CSV and supports real daily data supplied by the user. The synthetic generator uses seasonal, weekday, event and competitor signals plus seeded noise; the offered rate is constant. Thus price response is a scenario assumption, not learned from the demo history.

## Architecture

```text
Hotel history CSV or seeded sample
        |
Validation & chronological sorting
        |
Calendar, seasonal, event, relative-rate and competitor features
        |
Random Forest regression: sold / available rooms
        |--------------------> 30-day chronological holdout vs weekday mean
        |
Retrain on all historical dates
        |
Future calendar + manager event/competitor assumptions
        |
30-day occupancy forecast at reference price
        |
Capacity-constrained price grid search
        |
Daily rate, expected room sales, inventory, explanation
        |
Dashboard: static vs recommended KPIs / CSV export
```

Stack: Python, pandas, NumPy, scikit-learn, standard-library HTTP server, plain HTML/CSS/JS and SVG. No React, database, Docker, paid APIs, LLM or GPU needed for this prototype. The separate engine and server permit a future UI or deployment upgrade without changing pricing logic.

## Forecasting

Target y = rooms_sold / rooms_available. Features: weekday, sine and cosine of annual day-of-year, event flag, competitor rate / training median room rate, offered room rate / training median room rate. Random Forest averages predictions of 100 trees, max_depth=8, min_samples_leaf=4, seed=42. Last 30 dates are withheld; train only on earlier data, evaluate MAE in rooms/day. Baseline is mean occupancy fraction for each weekday from the training set multiplied by the test-day capacity. Test covariates are actual historical rates/events and treated as known; this is conditional backtesting, not a fully ex-ante forecast. Final model is retrained using all history. Forecast clips occupancy fraction to [0,1] and scales by manager capacity. The method is a supervised regression on calendar features, not a recursive autoregressive forecasting model. No claim of model superiority on unseen hotels.

## Pricing

Let Q be forecast rooms sold at reference rate P0, C be available rooms, s be assumed price sensitivity, P be candidate rate. Define D(P) = clip(Q - C*s*(P/P0 - 1), 0, C). s describes the change in occupancy fraction per unit proportional price change; it is not standard demand elasticity. A 10% price rise at s=0.65 reduces projected occupancy by 6.5 percentage points before clipping. Revenue R(P)=P*D(P). Select the candidate with maximum R(P) inside configured bounds from 121 evenly spaced rates plus P0. Candidate inclusion means the modeled optimum cannot be worse than static pricing under the same assumptions; this property is not evidence that real revenue increases. At interior, unconstrained optimum P = P0*(Q/C+s)/(2*s); the grid is simpler and also handles capacity and bounds. High forecast demand can support higher rates, low demand may warrant a discount. Example Q=90, C=100, P0=4000, s=.65: at P=4800, D=77 and R=369600, versus 360000 at P0. The optimizer may find another candidate with even greater modeled revenue. Expected room counts are fractional expectations; displayed rate is rounded, export keeps precision.

Explanations are deterministic facts, not an LLM: predicted occupancy at reference rate, weekday, competitor scenario input, event effect from toggling the event feature, direction and price sensitivity. Global impurity-based feature importance is associative and can be biased, not causal. Future enhancements: calibrated causal demand curve from controlled price variation, booking pickup curves, cancellations, uncertainty intervals, multiple room types, independent chronological evaluation, PMS integration and approvals.

## Verified demo results

For the bundled synthetic data: history 1,071 days; test MAE 4.154 rooms/day (weekday average 10.170); forecast 2026-12-07 to 2027-01-05. Default assumptions C=100, P0=₹4,000, s=0.65, bounds ₹2,800–₹5,200, competitor rate approximately ₹4,490. Modeled static revenue ₹8,453,063, optimized ₹8,469,095 (+0.190%); static occupancy 70.44%, optimized 67.71%; RevPAR ₹2,817.69 vs ₹2,823.03; expected ADR ₹4,169.16. These figures are generated by the model on synthetic history and assumed price response; not real revenue or external validation. See data/demo_result.json for precision. 11 unit tests passed; HTTP smoke passed; browser navigation blocked by environment. No deployment or real data validation.

## References (accessed Dec 7, 2026)

1. António, Almeida & Nunes (2019). Hotel booking demand datasets. Data in Brief. https://pmc.ncbi.nlm.nih.gov/articles/PMC6297060/ ; DOI 10.1016/j.dib.2018.11.126.
2. TidyTuesday public CSV and data dictionary: https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11 ; raw https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv
3. CoStar/STR glossary: https://www.costar.com/products/str-benchmark/resources/glossary
4. Dynamic pricing with demand disaggregation for hotel revenue management (2021). https://pmc.ncbi.nlm.nih.gov/articles/PMC8183332/ — separates forecasting, elastic demand simulation and constrained optimization. Our simplified model is not a reproduction.
5. Demand Estimation Using Managerial Responses to Automated Price Recommendations. https://pubsonline.informs.org/doi/10.1287/mnsc.2021.4261 — motivates distinguishing demand prediction and causal response.
6. IDeaS RMS: https://ideas.com/news/derbysoft-partnership-with-ideas/
7. Duetto RMS: https://www.duettocloud.com/en-us/rms-buyers-guide
8. RoomPriceGenie pricing guide: https://roompricegenie.com/hotel-pricing-strategies-free-guide/ ; survey https://roompricegenie.com/hotel-revenue-management-2026-survey-findings/
9. scikit-learn Random Forest: https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html ; temporal validation: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
10. TravelPlanner, ICML 2024: https://proceedings.mlr.press/v235/xie24j.html
11. SKU-110K single-class detection: https://docs.ultralytics.com/datasets/detect/sku-110k/
