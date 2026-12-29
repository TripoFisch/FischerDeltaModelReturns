# Which way does National Steel report flow?

Registered on December 29, 2026 UTC before computing flow statistics.
The CDEC metadata and CSV column headers have been read. The flow gauge
at National Steel uses sensor 20 in cfs and velocity uses sensor 21 in
feet per second, with stage at sensor 1 in feet. The service does not
clearly indicate whether positive flow is toward the river or marsh.
The model runs from channel 512 at the gates toward National Steel
on 513. Check signs independently of model error. Use the previously
examined six development dates in the gate audit. No other dates. Do not
score a forecast in this diagnostic.

## Sign and clocks

When the gates are open October 3–17 the water-surface difference between
Roaring River and National Steel should push discharge toward the lower
surface. Compare that gradient to the centered 30-minute change in
measured discharge and to discharge itself, de-meaning both. A wave
propagating down the channel and pressure losses can shift the phase.
Require at least 500 supported samples and a correlation magnitude above
0.4 for acceleration or discharge, with no opposing correlation larger
than 0.3. Require velocity and discharge to have consistent sign on at
least 95% of nonzero data. Cross-check direction on the independently
open remaining portion of September 9–17. Stop if the two intervals
disagree. This is evidence on data orientation, not proof of the rated
cross section. Do not choose the sign by simulated flow or salt fit.

Use the CDEC archive's fixed UTC−8 convention. Require blank data flags,
finite values in native units, stages within 20 feet of datum, absolute
velocity below 20 feet per second and absolute flow below 100,000 cfs.
Reject duplicate and off-grid observations in comparisons. Preserve input
hashes and gaps. Treat anomalous single readings as a robustness problem,
not a reason to discard data based on model residuals. No reserve dates,
operational changes, or new hindcast selections.
