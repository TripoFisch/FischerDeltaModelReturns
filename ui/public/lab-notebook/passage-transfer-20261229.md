# Do corrected aperture profiles hold on the rest of the archived tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-transfer-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

On the later 126 hourly states the original-grid wrong-way count fell from 112 to one of 756. The last slack-water failure prevents acceptance.

## Question

After selecting only on the first 25 hours, do the corrected currents preserve all old discharge assignments and the new local direction on every later hour?

## Method

Earlier geometry and continuity tests used the full pre-cutoff December 2026 model arrays. This is a temporal extension of the correction and transport tests only. Neither the later corrected fields nor the subsequent direction results have been inspected. Use each full hour from hour 25 through the last supported sample, every old contact and all six additions on each of three meshes. Keep the original mean-depth, still-Bay controlled setup. No synthetic timing pulse or historical station series enters these tests.

Freeze the cubic circulation correction with a uniform depth-transport target as primary, as chosen by the recorded development rule. Keep the velocity target and no-mean alternative as references. The separate edge refinement passed only for 1% transition strips with the two-constraint solve. Test that case unchanged. Preserve its very small angles as a qualification. No retuning from the new rows. Repeat all original flux, sign, closure, speed and precision tests. Show the fully double and rounded cases separately.

Record wrong-way launch counts for all active profiles and for stronger flows above 10% of each contact's own development maximum. Retain per-route and hourly tallies, the first differing cases, the true original velocity and contact widths, the maximum correction of the original depth-product discrepancy and previous unmodified results. Isolate float roundoff in converted speeds by retaining both the original and the corrected values.

## Measured

Require all qualified hourly discharges to meet the original thresholds, no wrong sign at the actual opening or launch and no new lateral integrated residual above the original absolute precision. Apply the original 10% peak-speed limit. Keep any local successes conditional where a global criterion fails. A result on prescribed model output is not a comparison with gauges.

## Results

At stronger flow, above 10% of the corresponding development peak, the original-grid count fell from 88 of 689 to zero. The two alternate layouts each improved from 98 wrong directions to one overall and from 77 to zero on stronger flows.

The polynomial profile had the intended direction on every opening. The existing launch at the first end of 464 had the wrong sign at hour 37, when the imposed volume rate was only 0.000615 m³/s in magnitude. The 1% edge refinement also failed at that opening.

The full-precision local closure discrepancy stayed below 0.000001 m³/s. Reduced precision reached 0.000152 m³/s on the original layout and failed the 0.0001 limit.

## Physics

The current at the opening and the current a short distance inside the triangle need not share a sign near slack. Representation precision also affects the water budget.

## Prediction

Earlier work already saw the branch hydraulic inputs. Only the later current reconstruction and local error checks were new. No external observation was scored.

## Decision

Reject the fixed launch and single-precision implementation. Test geometric and velocity-limited placements without changing the target flow.

## Limitations

The later values are physically autocorrelated with the first day, and prior diagnostics already used full-record channel statistics. The three grid layouts are structural sensitivities, not independent field replications.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the fixed launch and single-precision implementation. Test geometric and velocity-limited placements without changing the target flow.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-transfer-20261229.json)
