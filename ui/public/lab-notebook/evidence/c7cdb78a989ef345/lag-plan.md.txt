# Can a local timing check correct early or late salt peaks?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

Does the tide arrive at a consistent offset from its astronomical fit, and is that offset still useful after launch?

Reserve the latest 50 hours inside the historical week. Fit the astronomical product tide only on the previous 118 hours. Find the two least-squares shifts of the fitted wave over consecutive 25-hour closing blocks. Test quarter-hour shifts through two hours in both directions, removing the block means. Require 80 measured quarter hours per block.

Apply the average lag to the forecast's tidal part only, damped over five days. Compare an undamped lag, reversing the sign, using only the latest block and applying the average only when both blocks agree to 30 minutes or better. Use no shift if either block fails. Diagnose residual timing after launch with a separate two-hour lag search on supported 25-hour periods with enough observed variation. This last metric cannot enter a forecast.

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Require lower regional mean RMS at both leads on the two calendar checks and smaller residual timing errors than the unshifted calculation on common resolvable blocks. Keep flat and boundary cases visible.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

Use the exact [input receipts](../bay_tide_memory_20261229/inputs.json) and [launch hashes](../bay_tide_memory_20261229/archive.json) of the earlier study.
