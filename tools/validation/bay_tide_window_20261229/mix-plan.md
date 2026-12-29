# Can simulated water supply complement the measured tide shape?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Can an offset-corrected hydraulic simulation improve salt level while leaving the gauge to describe the fast tidal swings?

Separate this conditional check from the station predictions. Match the earlier six simulations by hash and clock. Compare the fixed 50% average of corrected hydraulic and gauge forecasts against an average of only their centered 97-quarter levels that leaves the entire gauge wave. Reverse the choice of wave and retain a quarter of the hydraulic wave as alternatives. Also compare fixed 50% averages incorporating the 360-hour echo and damped timing alternatives.

Use archived QUAL RMS only for matching station, date, observed count, clock and lead, and reproduce the old controls first. Keep the previously defined seven sites and stricter five-site comparison excluding Prisoners Point and Port Chicago. No QUAL claim outside supported pairs. Separate station diagnostics from historical reconstructions dependent on after-launch forcing.

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Require a better mean across the six launches for days 1–5 and the full period than the smooth midpoint, better than QUAL on both site sets, and no larger mean miss at Port Chicago or increased number of 5% losses. Keep the best and worst cases visible.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

Use the exact [input receipts](../bay_tide_memory_20261229/inputs.json) and [launch hashes](../bay_tide_memory_20261229/archive.json) of the earlier study.
