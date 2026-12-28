# Could a single slow water volume explain the Emmaton tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-storage-lag-20261227.html) · Delta salinity · 2026-12-27 · completed

A single well-mixed volume cannot explain both the delay and the weakening of Emmaton's dominant twice-daily tide across seasons.

## Question

Would exchange with one well-mixed volume delay and weaken the semidiurnal conductivity tide by the amounts seen at the gauge?

## Method

Fit the M2 conductivity oscillation on the exact supported timestamps for the measured, initialized and free series. Include an intercept, weekly linear trend, S2, K1 and O1 as nuisance terms across the event. Compare the observed to modeled amplitude ratio and phase lag with the one-volume relationship. A first-order storage response predicts a lag from zero to one quarter cycle and an amplitude ratio equal to the cosine of that lag.

## Measured

Require at least ten eligible days, at least 75 percent of expected timestamps, full rank and a positive measured and modeled M2 amplitude above 10 µS/cm. Report signed lag, amplitude ratio and departure from that relation also at Antioch, Jersey Point, Collinsville and Port Chicago. Treat simple storage as plausible for further study only if all three historical full events at Emmaton have positive lag below a quarter cycle and predicted ratio within 0.20 of measurement. Include the storm period when eligible. No parameter fitting or change to the model.

## Results

A single well-mixed volume cannot explain both the delay and the weakening of Emmaton's dominant twice-daily tide across seasons.

Measured amplitudes were 0.164, 0.486, 0.360 and 0.453 times the initialized simulation. Observed lags of 0.94, 1.61, 2.35 and 2.62 hours imply ratios of 0.889, 0.685, 0.374 and 0.242. September and the storm missed the 0.20 tolerance.

Collinsville met the rule four times, Antioch twice in three eligible cases and Jersey Point once in four. The measured oscillation at Port Chicago led the model and was stronger in eligible periods.

## Physics

The first-order response fails a necessary condition in September. The October result is borderline.

## Prediction

This is a signal check using target observations. It cannot improve those forecasts retrospectively.

## Decision

Reject a single storage correction for Emmaton. Check bank sampling and transport separately.

## Limitations

The first three replays use some later boundary information. The storm has 332 hours and gaps including the end at Port Chicago. All four use historical initial conditions. No matching two-week DSM2 conductivity series was available.

The short records limit the separation of nearby tidal frequencies. Passing this screen does not prove storage.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject a single storage correction for Emmaton. Check bank sampling and transport separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-storage-lag-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-storage-lag-20261227.json)
