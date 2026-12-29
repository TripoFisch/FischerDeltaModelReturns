# Can a small common component help the direct time shift without imposing a station correction twice?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-waveform-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Adding a small nonlinear component to a direct displacement improved every one of the 24 nominal traces.

## Question

A spatially distorted tide may have a stronger predicted response near a bend than the next reach along the tide.

## Method

Combine the direct displacement with one sixteenth of the difference between the forecast fast motion and the nonlinear tide and an alternative using only deviations outside the six major frequencies. Keep identical 72 h fallback and a pure shift control. Verify against previously sealed predictions with complete history. Include all real and artificial gaps and the earlier spare clocks.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water. Also require no nominal full-record loss over 5% against literal displacement and show all losses relative to the original short-phase estimate. Do not count the perturbations as independent measurements.

## Results

The full-window score fell from 265.82 unadjusted and 117.80 with the earlier three-day calculation to 105.67 for direct displacement and 100.31 for a one-sixteenth nonlinear increment. It improved all 24 against both adjusted controls.

The twelve pre-start traces averaged 103.85 after displacement and 100.08 with the increment. The final day of the main runs improved from 106.69 to 101.57. Retaining only the residual beyond six frequencies gave 102.78 over the main full periods and improved 22 against the direct estimate.

The combined estimate missed six turns, produced 28 false ones and averaged 11.39 minutes absolute lag among matches. The unadjusted count was nine and 24. A stressed weekly or full error rose by as much as 46.90%. All 1,080 earlier control scores reproduced and the largest normalized volume residual was below 1.6×10⁻¹⁶.

## Physics

A small forecast of additional shape can contribute beyond simply moving a wave in time. It does not fix channel propagation.

## Prediction

Both clocks improved on average, with no damaging full-window nominal loss. Extra false events and clock stress prevent general adoption.

## Decision

Take the one-sixteenth increment to all seven remaining registered sites without fitting new station weights. Retain the research boundary.

## Limitations

Flow errors in m³/s. A turn is matched once with a same-direction crossing no more than 90 minutes away. Time errors average matched events only. Earlier three-day windows and the six known replay dates remain separate. The tests use local short histories and a full simulated water trace, and do not constrain individual junctions. No measured future flow enters the fit.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-waveform-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-waveform-20261229.json)
