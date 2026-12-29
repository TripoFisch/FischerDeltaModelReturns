# Can a local timing check correct early or late salt peaks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-lag-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Estimating a local timing offset reduced typical early timing errors in both later groups. Port Chicago and the development dates showed why that adjustment alone is risky.

## Question

Does the tide arrive at a consistent offset from its astronomical fit, and is that offset still useful after launch?

## Method

Reserve the latest 50 hours inside the historical week. Fit the astronomical product tide only on the previous 118 hours. Find the two least-squares shifts of the fitted wave over consecutive 25-hour closing blocks. Test quarter-hour shifts through two hours in both directions, removing the block means. Require 80 measured quarter hours per block.

Apply the average lag to the forecast's tidal part only, damped over five days. Compare an undamped lag, reversing the sign, using only the latest block and applying the average only when both blocks agree to 30 minutes or better. Use no shift if either block fails. Diagnose residual timing after launch with a separate two-hour lag search on supported 25-hour periods with enough observed variation. This last metric cannot enter a forecast.

## Measured

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Require lower regional mean RMS at both leads on the two calendar checks and smaller residual timing errors than the unshifted calculation on common resolvable blocks. Keep flat and boundary cases visible.

## Results

Over days one to five, older RMS fell from 166.92 to 164.39 µS/cm for 111 starts and recent RMS from 346.44 to 344.05 for 210. Two-week values fell from 284.68 to 284.06 and 402.88 to 402.06.

Mean absolute shift on 237 usable older blocks fell from 41.46 to 33.99 minutes. On 556 recent blocks it fell from 58.33 to 55.63 minutes. On 277 development blocks it rose from 44.51 to 53.83 minutes.

At Port Chicago the recent two-week timing error rose from 22.18 to 23.45 minutes while RMS fell from 2,195.94 to 2,181.85. This measures shape alignment. A station clock fault cannot be inferred.

## Physics

The timing estimate measures disagreement in wave shape. It cannot separate clock error, tide propagation and changing concentrations. The underlying model remains unchanged.

## Prediction

The early regional timing gains depend on date and station.

## Decision

Keep the lag as a research control and challenge it on earlier launch clocks.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Keep the lag as a research control and challenge it on earlier launch clocks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-lag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-lag-20261229.json)
