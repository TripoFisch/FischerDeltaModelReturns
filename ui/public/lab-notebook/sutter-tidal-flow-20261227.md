# Why do Sutter Slough forecasts run upstream so often?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-tidal-flow-20261227.html) · Delta salinity · 2026-12-27 · completed

Sturgeon showed upstream flow at 356 quarter-hour sample points in Sutter Slough while the measured flow stayed downstream. DSM2 had 352 such samples.

## Question

Is this a flow sign, measurement location, timing, mean transport or tidal response problem? Can the unnecessary reversals be removed without suppressing real tides?

## Method

Trace the station through the Sutter and Steamboat forks and the sign and timing of the recorded fields. Reproduce the two historical water windows. Compare the existing solver and DSM2 against the same observed flow and fixed-lag measurements where available.

## Measured

Same-time flow RMSE, bias, sign counts, tidal amplitudes, paired lags, retained periods, conservation and adverse changes upstream and downstream.

## Results

Sturgeon showed upstream flow at 356 quarter-hour sample points in Sutter Slough while the measured flow stayed downstream. DSM2 had 352 such samples.

December 5–10 gave 45.23 m³/s error against 45.09 for DSM2. December 15–25 gave 50.84 against 50.74. The model’s 12.42-hour amplitude was about five times the measured amplitude in each period.

All 1,569 overlapping velocity readings were positive. Converted discharge matched the scoring archive exactly. The sensor extract ends 63 quarter hours before the second window ends. Day-old readings scored 4.87 and 7.06 m³/s on their matched subsets.

## Physics

Stage still varied and the measured velocity supports the sign of discharge. The overstrong modeled tidal response coincides with a mean flow deficit.

## Prediction

The two solvers have similar errors in both historical windows. The lag tests compare measurements at fixed intervals.

## Decision

Keep real reversals possible. Test the shared upstream flow and distribution between branches together.

## Limitations

The two December hindcasts were already known. A historical lag uses an earlier timestamp without a telemetry delay. Neither provides an independent issued forecast.

The circulation tests preserve junction flow but have no stage or momentum response.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep real reversals possible. Test the shared upstream flow and distribution between branches together.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-tidal-flow-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-tidal-flow-20261227.json)
