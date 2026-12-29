# Can two tidal clues work together without inventing a pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-join-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Giving equal weight to the guarded replay and the recent tidal timing estimate lowered average conductivity error in all three periods, including when we moved launch back a week.

## Question

A moving tidal lag helped many older cases. A 15-day recurrence helped at Port Chicago. Can a local agreement check choose their contributions?

## Method

Fix a mixture before reading the shifted trials. Start from the damped lag estimate. Replace up to half its tidal anomaly with the 15-day centered measured anomaly according to the agreement of the latest 50 hours with the prior cycle. Replace missing values with the lag estimate. If either 25-hour phase block lacks support, use the unshifted method underneath the same agreement test.

Compare a simple equal average of the two guarded methods, a shift of the measured echo by an extra 15 minutes to approximate 29 lunar semidiurnal periods and a second, consecutive agreement guard requiring support in both 50-hour blocks. Also try projecting the earlier observed departure from the astronomy of that time onto the current forecast, adding half its coherent departure to the timed wave. Keep the calibrated pool and direct weekly control unchanged.

On the original dates include a separate 50% mixture with the archived corrected hydraulic replay and check the two QUAL station sets. On the shifted dates compare only station methods. Record date and station omissions on the full primary periods and motion artifacts from missing inputs.

## Measured

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Flag for further study only if the combined forecast beats both the original and damped-only control in both calendar groups at days 1–5 and full horizon and has no extra 5% losses. Check whether the estimated benefit survives the shifted seven-day clocks. Retain isolated wins and harms separately.

## Results

The equal average lowered two-week mean RMS from 206.95 to 203.28 µS/cm in development, 284.68 to 283.48 on older checks and 402.88 to 398.18 on recent checks. It won 70 of 107 older and 125 of 213 recent cases, losing 33 and 74. None of these losses exceeded 5%.

Days one to five improved from 166.92 to 161.71 and from 346.44 to 340.49 on the two later groups. Earlier launches improved from 214.14 to 210.48, 231.89 to 228.45 and 329.08 to 325.90 over seven days. One recent five-day case and one older shifted seven-day case worsened by more than 5%. This fails the proposed safeguard.

Applying the two corrections in sequence increased older error to 286.10 while reducing recent error to 397.25 and Port Chicago to 2,081.67. In a separate conditional hydraulic mixture the equal average scored 579.08 versus QUAL at 859.41 on 21 shared cases. The clearer 15 scored 486.78 against 616.17, slightly worse than our old midpoint at 486.07. Dropping one station or date kept the sequential correction’s recent two-week gain positive but reversed some older gains.

## Physics

The two station estimates exploit independent mechanisms for phase and waveform, but share the same source records. The underlying model remains unchanged.

## Prediction

The equal average improves regional errors. The early-window losses violate the 5% safeguard.

## Decision

Require a separate safety test of the equal average before any operational use. All scores reuse known dates. Keep the operating solver unchanged.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Require a separate safety test of the equal average before any operational use. All scores reuse known dates. Keep the operating solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-join-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-join-20261229.json)
