# Can simulated water supply complement the measured tide shape?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-mix-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The hydraulic replay helped estimate salt levels. Replacing the local wave with the entire simulated wave lost some of that gain.

## Question

Can an offset-corrected hydraulic simulation improve salt level while leaving the gauge to describe the fast tidal swings?

## Method

Separate this conditional check from the station predictions. Match the earlier six simulations by hash and clock. Compare the fixed 50% average of corrected hydraulic and gauge forecasts against an average of only their centered 97-quarter levels that leaves the entire gauge wave. Reverse the choice of wave and retain a quarter of the hydraulic wave as alternatives. Also compare fixed 50% averages incorporating the 360-hour echo and damped timing alternatives.

Use archived QUAL RMS only for matching station, date, observed count, clock and lead, and reproduce the old controls first. Keep the previously defined seven sites and stricter five-site comparison excluding Prisoners Point and Port Chicago. No QUAL claim outside supported pairs. Separate station diagnostics from historical reconstructions dependent on after-launch forcing.

## Measured

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Require a better mean across the six launches for days 1–5 and the full period than the smooth midpoint, better than QUAL on both site sets, and no larger mean miss at Port Chicago or increased number of 5% losses. Keep the best and worst cases visible.

## Results

Across 213 full recent cases, holding scored 576.92 µS/cm, the corrected simulation 370.85 and the existing midpoint 311.02. Using the station wave alone scored 322.73, a quarter simulated wave 310.44 and the full simulated wave 345.56.

The half replay midpoint scored 309.06 and lowered Port Chicago error from 1,856.48 to 1,798.32. It beat QUAL on 19 of 21 shared cases, averaging 576.02 against 859.41. On the 15 clearer matches, it won 13 with 487.54 against 616.17. Our previous midpoint scored 486.07 on those 15.

The five-day mean fell from 287.10 to 284.06 on recent cases but rose from 442.50 to 444.95 on the clearer subset. Later forcing can enter these reconstructions. There is no like-for-like issued forecast comparison.

## Physics

The simulation supplies a conditional transport history. The adjustment modifies a concentration estimate at a sensor and cannot close a salt budget. The underlying model remains unchanged.

## Prediction

The full matched comparison favors the conditional mixture. Some of the clearer matches regress against our earlier method.

## Decision

Keep the earlier hydraulic midpoint as a control. Require broader evidence before changing the model.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Keep the earlier hydraulic midpoint as a control. Require broader evidence before changing the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-mix-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-mix-20261229.json)
