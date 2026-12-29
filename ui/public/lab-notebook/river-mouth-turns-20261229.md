# Can a very short apparent reversal be separated from the tidal motion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-turns-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Suppressing very short predicted reversals left nearly all of the mismatch intact.

## Question

A deterministic pulse lasting fewer samples than a timing tolerance may be spurious, or a genuine gate event. It is unsafe simply to erase observed turns.

## Method

Count one- and two-sample observed reversals with the original truth unchanged. Test damped high-frequency estimates only on the prediction. Use a symmetric three-tap binomial filter with quarter-hour spacing, a five-tap alternative and a separate replacement of only predicted opposite-sign islands strictly shorter than half an hour surrounded by matching signs. Preserve the full integrated adjustment on the five-minute grid. Compare the same event tolerance, missed hours, false hours and false turns. Do not edit observed readings.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water. Also require no nominal full-record loss over 5% against literal displacement and show all losses relative to the original short-phase estimate. Do not count the perturbations as independent measurements.

## Results

Only two complete short sign intervals were counted in the four-site observed test. Replacing predicted islands shorter than half an hour produced no full-period win over the direct shift.

Three- and five-weight smoothing reduced average error from 105.67 to 104.79 and 104.27. They improved 14 and 13 records against the literal estimate. They retained six missed turns and 30 false, with mean timing errors of 11.55 and 11.44 minutes.

The five-weight variant still allowed up to 49.68% harm under stresses. The smaller nonlinear increment gave 100.31 with fewer false events.

## Physics

Applying a filter to the forecast can shift the reported time of a turn without correcting an erroneous current. Observed values were preserved.

## Prediction

Smoothing reduced ordinary RMS error slightly but missed the event and adverse timing requirements.

## Decision

Reject removing short turns as a general solution. Check the other tributaries independently.

## Limitations

Flow errors in m³/s. A turn is matched once with a same-direction crossing no more than 90 minutes away. Time errors average matched events only. Earlier three-day windows and the six known replay dates remain separate. The tests use local short histories and a full simulated water trace, and do not constrain individual junctions. No measured future flow enters the fit.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-turns-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-turns-20261229.json)
