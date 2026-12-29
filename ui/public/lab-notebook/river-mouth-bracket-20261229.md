# Can a local estimate protect an accurate solution when the timing itself is ambiguous?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-bracket-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A wider timing allowance sacrificed most of the benefit without eliminating the local failure.

## Question

Committing to an exact lag can cause harm if a quarter hour of measured offset is a recording artifact.

## Method

Use a single smooth displacement and gain as before. On forecast water only, bound the phase correction to a quarter of the measured offset when a one-sample offset would reverse its sign, otherwise subtract one sample. Also test a hold zone twice this wide, a gain-only control, and an alternative that bounds the total departure in RMS units by 5% of the predicted fast motion. Recompute scale on model output only. Report the trade in sharpness, timing and event counts.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water. Also require no nominal full-record loss over 5% against literal displacement and show all losses relative to the original short-phase estimate. Do not count the perturbations as independent measurements.

## Results

The quarter-hour soft bound reached 144.77, the half-hour alternative 177.29 and the 5% RMS cap 228.60. The unrestricted direct estimate gave 105.67. The earlier estimate gave 117.80.

The worst weekly or full-period loss was 8.02% with each phase allowance. Limiting the amplitude of the entire increment still permitted an 11.88% loss against uncorrected flow.

The cap missed seven turns with 26 false and an 18.93-minute lag. Each wider phase option missed 11 and gave 36 false.

## Physics

Bounding predicted energy does not guarantee bounded error if the reference was already close to the observed phase.

## Prediction

None passed both the accuracy and clock criteria.

## Decision

Reject universal phase and RMS limits. Preserve the clock perturbations as failure tests.

## Limitations

Flow errors in m³/s. A turn is matched once with a same-direction crossing no more than 90 minutes away. Time errors average matched events only. Earlier three-day windows and the six known replay dates remain separate. The tests use local short histories and a full simulated water trace, and do not constrain individual junctions. No measured future flow enters the fit.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-bracket-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-bracket-20261229.json)
