# Can a local estimate protect an accurate solution when the timing itself is ambiguous?

Registered December 29, 2026 UTC before evaluation.

Committing to an exact lag can cause harm if a quarter hour of measured offset is a recording artifact.

Use a single smooth displacement and gain as before. On forecast water only, bound the phase correction to a quarter of the measured offset when a one-sample offset would reverse its sign, otherwise subtract one sample. Also test a hold zone twice this wide, a gain-only control, and an alternative that bounds the total departure in RMS units by 5% of the predicted fast motion. Recompute scale on model output only. Report the trade in sharpness, timing and event counts.

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water. Also require no nominal full-record loss over 5% against literal displacement and show all losses relative to the original short-phase estimate. Do not count the perturbations as independent measurements.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.
