# Are the salinity loads split correctly between Tom Paine’s two modeled returns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-pair-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Combining the two upstream drainage concentrations reduced Tom Paine station error on every complete development period. September’s last day and alternative station locations expose serious losses.

## Question

How much of the sensor error could arise from distributing a known total load between nearby agricultural drains?

## Method

Hold all water and summed conductivity flux fixed. Compare a common inflow concentration, full label exchange and a causal daily memory of the contrast between sources.

## Measured

Exact supply audit, tracer balance, local and remote station errors, complete-window and lead checks against the archived model and last reading.

## Results

Both prescribed inflows were constant at 0.08495054 m³/s. The largest relative error in their combined instantaneous EC load was 1.4 × 10⁻¹⁶. The one-day memory needed no clipping. The six water histories, transport step counts and all concentrations outside the target matched their controls exactly across all 18 replays.

At the registered point the five ordinary periods averaged 472.18 µS/cm error. A common return concentration reduced this to 358.15. Fully reversing the two assigned concentrations produced 331.07. Giving the contrast one day of memory worsened the result to 474.29.

At the surveyed platform the common concentration improved four periods and reduced the five-period mean from 572.82 to 374.95 µS/cm. The November 19 supplement had 1,328 later readings. At the ordinary position their error fell from 475.81 to 457.53. At the platform it rose from 454.84 to 457.10.

September 3’s last day worsened from 222.27 to 281.66 µS/cm after sharing the return load. Its hourly comparison rose from 223.12 to 279.87. Removing the most influential reading left a 55.33 µS/cm loss. All four scale tests agreed. The reversed labels lost 76.68% on that lead. The memory case avoided registered lead vetoes but failed two platform windows.

Across all 233 station periods the original, common, reversed and delayed cases averaged 433.93, 431.48, 430.90 and 433.97 µS/cm. They beat holding the last value 96, 96, 97 and 96 times out of 231. At Tom Paine, the common case and original each beat holding twice in five ordinary periods. There is no matched DSM2 comparison here. All separately matched series stayed unchanged.

## Physics

Equal assigned water makes salt allocation influential. A full label reversal performing this well suggests substantial uncertainty in assignment or downstream mixing. It does not establish an actual label error, a shared source or current field discharge.

## Prediction

The common assignment lowers mean error and preserves the full-period holding count. The late September loss survives more conservative readings and exceeds the 5% limit. A delayed contrast falls short on the mean.

## Decision

Keep the original input. Test a shifted pair and conservative uncertainty over several returns before interpreting any one pair as a real outfall correction.

## Limitations

An historical drain inventory is not independent evidence that either modern outfall was assigned incorrectly. Each test preserves total input, not the undocumented capacity of each physical outfall.

## Reproduction

Use the six dates and tjbase control of the transport clock study. Run tp_pair.py CASE ARM separately for dcmean, dcswap and dclag. Run tp_pair_review.py tp-pair-pilot aug19 oct03 nov02, then tp_pair_review.py tp-pair aug19 oct03 nov02 sep03 oct18 nov19. Read platform and registered supports separately.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all 18 fixed-water controls and kept the contrary late windows.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-pair-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-pair-20261229.json)
