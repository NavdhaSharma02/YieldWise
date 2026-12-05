# Interview preparation — Yieldwise

## 30-second pitch

Hotels have a fixed number of rooms, but demand changes every day. Empty rooms represent lost revenue, while pricing too cheaply during busy days leaves money on the table. Yieldwise uses historical occupancy, seasonality, events and competitor rates to forecast room demand for the next 30 days. It evaluates feasible prices under a transparent price-sensitivity assumption, recommends a rate for each day, and compares projected revenue and RevPAR with static pricing. The hotel manager can inspect the rationale, change assumptions and export the plan. Our proof of concept uses synthetic data and does not claim measured business uplift.

## Learn it as a story

Imagine a hotel with 100 rooms and a ₹4,000 room price. On Tuesday it expects 40 bookings; on Saturday it expects 90. One fixed rate might be wrong for both days. First we need a forecast: feed historical occupancy and known calendar/event inputs into many decision trees. Their average prediction gives an expected occupancy percentage. Then we ask a different question: what if we changed the price? A transparent sensitivity parameter simulates how expected sales respond to a higher or lower price. We evaluate candidate prices within manager-approved bounds, cap sales at available rooms, and recommend the rate with highest modeled revenue. The dashboard compares the strategy against keeping the old rate. The AI forecasts; the optimizer decides under assumptions; the human approves.

## Questions you should know

1. **Why Random Forest?** It captures nonlinear interactions (weekend + events + seasonality) with tabular data, low CPU cost and little feature scaling. It is an ensemble of decision trees whose predictions are averaged. It is not always better; compare with baseline MAE.
2. **Why not LSTM or LLM?** Small structured dataset, no need for deep network or generative text. Random Forest is simpler to train, test and explain. LSTM might be useful with richer time series and larger data; not required here.
3. **What is target?** Historical rooms sold / rooms available. The model predicts realized occupancy at reference rate, not unconstrained demand.
4. **How avoid leakage?** Chronological split; last 30 days held out, feature reference computed from training only. No future target is a feature. Test competitor/events are assumed known, so report conditional evaluation.
5. **How validate?** MAE is average absolute room-count error. Compare against historical weekday-average baseline. Synthetic default 4.154 vs 10.170 rooms/day, not external accuracy.
6. **Why not use accuracy percentage?** Regression predicts numeric quantities; MAE is interpretable. Classification accuracy is not appropriate.
7. **What makes prices dynamic?** Price grid evaluated independently for each forecast day. Higher predicted occupancy shifts the revenue-maximizing rate higher; sensitivity and constraints matter.
8. **Is sensitivity learned?** No. It is manager-controlled scenario input. Historical price and demand are confounded. Controlled variation, experimentation or causal methods are future work.
9. **Why RevPAR?** Revenue per available room balances selling price and occupancy. Revenue / capacity; ADR x occupancy fraction. ADR is revenue / sold rooms. A hotel can raise RevPAR while lowering occupancy.
10. **Why not maximize occupancy?** A 100-room hotel selling 100 at ₹2,000 earns ₹200,000; selling 80 at ₹4,000 earns ₹320,000. Occupancy alone misses price.
11. **What if forecast exceeds capacity?** Forecast fraction clipped to [0,1]; optimizer clips expected sales to [0,C]. Latent unobserved demand at sold-out dates remains unknown.
12. **Where does competitor information come from?** Historical CSV and manager-provided future scenario, not live scraped prices. Events are also explicitly configured.
13. **How do you explain a price?** Show reference occupancy, weekday, competitor assumption, event counterfactual if applicable, price direction and sensitivity. Global feature importance is not causal or per-row SHAP.
14. **What is unique?** CSV-first lightweight decision support, transparent assumptions, configurable safeguards, scenario comparison and evaluation. Forecasting/dynamic pricing already exist commercially; no claim of invention.
15. **Is the uplift real?** No. Both strategies use the same modeled demand curve and the candidate grid includes the static rate. Real validation would require independent demand calibration and controlled rollout.
16. **What if historical demand is inaccurate?** Validate schema, reject inconsistent inventory, use MAE and baseline, show limitations; add uncertainty and fallback policies in future.
17. **Complexity?** For 30 days and 121 candidate prices, optimization is O(30*121), essentially constant for demo. Model training cost depends on rows, trees, features and depth.
18. **Production architecture?** PMS/booking ingestion, persistent hotel/date/forecast data, scheduled retraining, monitoring, permissioned approval, channel manager publishing, audit trail. Not in prototype.
19. **Why Python rather than Java?** Python ecosystem gives mature ML and numerical libraries, and avoids boilerplate. The optimizer is language-agnostic.
20. **Limitations?** Synthetic data, one room category, price sensitivity assumption, simple competitor/event scenario, capped realized occupancy, conditional holdout, no live market/PMS integration.
