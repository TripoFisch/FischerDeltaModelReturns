# Can a sparse reconstruction along the actual five-minute paths beat a steady graph?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-backprojection-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Following the water back from the instruments helped the typical launch. Most of the apparent information repeated the same tidal signal.

## Question

A spatially regular field may wrongly extend a coastal error through a salinity front. Observations during the last tide constrain an earlier unknown field and where it ends up.

## Method

High-risk trial. Use the adjoint of prior water transport to link startup unknowns to each prelaunch meter and time. Estimate a minimum-norm correction in the earlier water, propagate to issue and subtract the modeled effect of the standard update only on its coverage. Compare independent observation noise, common meter bias, multiplicative anomalies and finite influence decay. Keep wall-clock and salt budget controls. Verify with direct marker probes, gauge omission, rank and operator checks. No future hydraulics.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

There were 1,033 to 3,429 usable observations per launch, but an effective dimension of only 1.14 to 2.67 under the identity scaling. Seventeen of 18 earlier gauge omissions improved. The direct transport probe differed by at most 8.1 × 10⁻¹⁴.

With fractional corrections, mean site and launch error fell from 433.93 to 432.98 µS/cm. There were 209 improvements across 233 comparisons. Clock, reading and location perturbations left the mean between 432.94 and 433.03. The largest stressed increase was 3.34%.

The matched DSM2 test improved from 10 wins to 12 in 15, at 606.52 against 616.17 µS/cm. On 21 broader pairs the result was 16 wins and 852.19 against 859.41. The number beating a constant last reading stayed at 96 of 231. The two additional western gauges averaged 4,031.48 and lost slightly.

## Physics

Reversing the observation operator preserves the earlier model pathways. Most repeated readings add little independent information about upstream salt.

## Prediction

The small gain survives several measurement perturbations. It does not explain the much larger residual error in the marshes.

## Decision

Keep the relative update for comparison against longer histories. Withhold a change to operational initial conditions.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-backprojection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-backprojection-20261229.json)
