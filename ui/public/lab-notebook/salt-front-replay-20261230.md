# Can a passing salt front explain why the Collinsville correction fails?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-front-replay-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Matching the size of the salt swings improved the two-week average on all six starts. Five large early losses and a small deterioration at Collinsville prevent adoption.

## Question

Does a change in salt-pulse shape, rather than a constant shift across a tidal day, improve the hydraulic replay and its combination with station estimates?

## Method

Keep six authorized recent starts and 43 stations. Pin separate historical hydraulic fields, old local histories and the lag and echo outputs before loading any verification. Check the original 25-hour additive shift with its 120-hour relaxation reproduces the previous corrected trajectory. No target material in predictor arrays. Do not substitute an observed tide for a modeled tide.

On each 25-hour window weight the decaying adjustment in proportion to local modeled concentration, then separately by absolute local time slope as a proxy for passage of a front. Normalize weights to average one, blend halfway toward uniform to limit extrapolation, retain the same decay and report clipping. Third test uses quantile transport. Use the opening modeled and last observed 25-hour distributions on paired slots. Estimate the departure at each rank, remove its mean and apply half the rank departure to modeled concentrations by rank in successive 25-hour blocks. Center each adjustment, including a partial last block. Require 75 paired observations as before. Keep nonnegative conductivity.

Score each hydraulic curve alone and at the original equal blend with the station series, on identical targets. Score shift removal too. Report mean station RMSE and MAE on dense observations for days one to five, full interval, day 14, each date and station. Compare 21 and 15 earlier matching QUAL records. Examine Collinsville, Jersey Point and Port Chicago separately. Demand aggregate improvement in both metrics, gains on at least four dates, no loss above 5 percent at an individual site-start and no fall in competitor wins. These are diagnostics on repeated dates and cannot authorize a live forecast change.

## Measured

Absolute and squared errors, dense coverage, hydraulic and paired competitor margins, clipping and normalization.

## Results

The rank adjustment reduced full-window RMSE from 370.85 to 365.91 µS/cm for the corrected hydraulic replay. The equal combination with station estimates improved from 309.76 to 307.94 across 213 dense station starts. Absolute error fell from 255.30 to 253.55. No full-window loss exceeded 5 percent. Day 14 changed little and its absolute error rose slightly.

At five days the combination improved from 285.24 to 280.28 but missed the local safeguard at Antioch, Sherman Island, Hunter Cut, Garwood Bridge and Hood. Weighting by concentration changed the full-window combination to 309.83. Weighting by slope raised it to 311.77 with 26 large losses.

The combined two-week replay improved at Port Chicago from 1,821.55 to 1,802.09 and worsened at Collinsville from 1,146.93 to 1,149.06. At Jersey Point the five-day error fell from 165.63 to 155.73.

On the common 21 records, the rank combination scored 575.96 against 859.41 for DSM2 QUAL over both weeks. Wins remained at 19. On the 15 better aligned records the same calculation scored 486.79 against 616.17, winning 13. The narrower comparison slightly favored the former combination at 486.78.

Before taper and clipping, block averages matched within 0.000000000003 µS/cm. The original adjustment needed 398 negative predictions clipped to zero. The rank variant needed 59. Three controls passed and all saved scores repeated.

## Physics

Saltier portions of the modeled tide can carry a different error from fresher portions. Matching their ranks changes the distribution while preserving the modeled sequence. This does not establish which transport mechanism caused the error.

## Prediction

These are conditional hydraulic replays on reused dates. Later forcing might have been known only in retrospect. They cannot establish a live advantage over DSM2.

## Decision

Retain rank adjustment as a research comparison. Test how stable the inferred tide shape is across earlier tidal days, and whether flow transitions explain the Collinsville error. Leave the live solver unchanged.

## Limitations

Concentration at a sensor is not conserved water volume. A temporal gradient can reflect local mixing or transport. Hydraulic forcing may be known only in retrospect.

## Reproduction

Follow the front replay guide with the six original independent hydraulic and history inputs, then verify the locked predictions and matched score files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Reproduced both forecasts and scores. Corrected a collision between the site identifier and station error column and reran the evaluator with unique site-period and named-site assertions before deciding.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-front-replay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-front-replay-20261230.json)
