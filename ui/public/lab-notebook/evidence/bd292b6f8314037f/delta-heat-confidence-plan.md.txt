# How far should the forecast trust a historic seasonal baseline?

Registered before evaluation on December 28, 2026 UTC.

Natural year-to-year differences and sensor offsets can limit the value of a historical average even when it improves most dates.

Use two independently specified priors for the seasonal correction relative to the guard. First give equal weight to retaining the level and to following the seasonal curve, the neutral midpoint when neither estimate has a known advantage. Second use the fraction of annual-curve differences explained by the within-season signal, estimated from historical between-year variance versus pooled anomaly variance. Third weight by local uncertainty using prior 28 days of daily thermal departures against their historical spread. No lookup of particular stations or months.

Apply climate checks unchanged and preserve the observed starting temperature. Consider all registered confidence, cycle and inertia alternatives together before unlocking 2023.

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.
