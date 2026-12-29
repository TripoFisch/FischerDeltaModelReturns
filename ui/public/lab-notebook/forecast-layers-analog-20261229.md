# Can a forecast find earlier tides that moved the same amount of water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-analog-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Matching the distance traveled by the tide reduced the winter conductivity miss, but lost to harmonic timing in summer.

## Question

Can local history translate an upcoming tide into a vertical salt profile and a current difference without predicting the future salt concentration at each end?

## Method

Use only the first fortnight to form a library of quarter-hour states at each site. Create states from the fitted mean tidal current, acceleration, tidal excursion from its zero-mean harmonic primitive, and trailing absolute travel over three and twelve hours. For the prelaunch tidal proxy, use the first-half fit throughout. Include a geometric sensitivity adding the prelaunch pressure-derived profile anomaly and forecast slope. Scale each coordinate by its training standard deviation.

Match forecast states to earlier states by squared Euclidean distance after this scaling. Retain one nearest match per UTC training day and take the average of the nearest four distinct days. Test the median instead, and a phase-only version omitting the three and twelve hour travel coordinates. Use the resulting prelaunch salt difference and signed half-shear with the unmodified forecast velocity mean. Include a no-lookahead history test. Use fallback prelaunch means for shorter unsupported records and disclose counts.

## Measured

Compare errors to lunar, current-memory, last reading and fortnight mean by station and lead. Keep false opposing flows and lost turns, and judge analogs on transfer across the three Bay Point analyses. Do not fit a neighborhood size to the answers.

## Results

At Bay Point the four-day travel analog reduced January difference error from 2,900 to 1,761 µS/cm against the seven-band tide. The two summer errors rose from 1,282 to 1,331 and 1,255 to 1,414.

Travel beat the fortnight mean at all three Bay Point launches and the direct tide only once. Mean two-layer current error fell from 20.84 to 20.70 cm/s with five improvements over six tests.

Training hashes matched across launches. The analog receives only the prelaunch dictionary and projected tidal clock. The subsequent combined trial repeats its neighbor selection under a target-file access guard.

## Physics

Recurrent travel and phase are plausible indicators of mixing history but they cannot sense a new inflow or an unseen salt front.

## Prediction

The winter salt gain is large enough to pursue. The summer reversal prevents choosing this as a general replacement.

## Decision

Keep phase and travel as alternate ways to predict shear and salt under a more accurate tide.

## Limitations

A repeat tidal state does not imply similar freshwater forcing, winds or available salt. The coordinates in this experiment are reconstructed prelaunch. Archive quality and physical similarity may change across seasons.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep phase and travel as alternate ways to predict shear and salt under a more accurate tide.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-analog-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-analog-20261229.json)
