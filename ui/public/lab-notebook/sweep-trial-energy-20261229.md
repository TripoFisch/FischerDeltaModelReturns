# Does retaining turbulent energy through slack improve the current at the next turn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-energy-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Carrying an estimate of squared speed won 59 of 80 comparisons. The implicit energy calculation won 57. Both lost opposing-current detections.

## Question

Two alternative ways to remember the last tide disagree near a turn. Could a decaying energy supply help when the velocity is very small?

## Method

Relax squared speed with the same single time constant and use its nonnegative square root as the multiplier of the current. As an alternative evolve squared speed using the source speed cubed minus the carried speed cubed. Normalize by the prelaunch mean fitted speed so that linearization at that speed gives the same relaxation time. Integrate with a nonnegative backward Euler step, solving the monotone cubic for speed. Fit the earlier interaction shear residual with both alternatives separately. Do not infer actual turbulence from the response fit.

## Measured

Require no increase in axial or vector speed error over 14 days, days 1–5 and day 14 for each group compared with interaction. Require lower shear RMS error, no axial loss above 5% and no fewer hits or additional false calls at 2 cm/s. Require no worse flood or ebb timing with 90-minute penalties and no mean closure error above 1e−12 m/s. Check 1 and 4 cm/s and campaign omissions. No operational decision from an individual gain. The cubic must have residual under 1e−10 in m²/s² for every minute and remain inside the interval between the previous carried speed and the instantaneous speed.

## Results

The squared-speed method reduced mean axial error by 0.131 mm/s at the earlier Bay sites and 0.089 mm/s inland. The earlier outside group lost 0.010 mm/s. The largest individual loss was 0.84%. The method missed 12 additional opposing profiles with the total number of false calls unchanged.

The cubic response reduced average error by between 0.005 and 0.161 mm/s in each group. Its worst individual loss was 1.02%. It lost 13 hits and added four false calls. Both energy calculations gained five correct inland calls, with 38 and 36 additional false calls respectively.

The cubic residual stayed below 2.3 × 10⁻¹⁵ m²/s² at every minute. The selected speeds were nonnegative and stayed between their previous value and the forcing speed.

## Physics

Energy can persist after the current weakens. These tests use a velocity-based estimate of that persistence. No direct turbulence measurements are available here.

## Prediction

The small velocity gains survived the numerical controls. The reversal and timing criteria still failed at several groups.

## Decision

Keep the energy tests in the record. Do not use the implicit response as a parameterization of measured turbulence.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-energy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-energy-20261229.json)
