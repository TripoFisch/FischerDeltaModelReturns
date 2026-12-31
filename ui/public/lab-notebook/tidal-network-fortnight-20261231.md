# Can the network solver keep the same first two days and keep running?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-network-fortnight-20261231.html) · Forecast verification · 2026-12-31 · completed

All eight private networks ran longer. Seven reached fifteen days from the marine observation. Seven regions also had at least one stored value outside the overlap limit, so this first extension did not pass.

## Question

Can the eight tidal reaches run through the available forcing without changing the original first 48 hours of modeled water?

## Method

Use an isolated copy of the December 31 store and run the production Sturgeon network solver on Bay. Keep the original measured levels, discharge and salt drivers. Retrieve only the missing later astronomical tide predictions at each US station with its configured datum and offset, preserving all existing times. Do not substitute a repeat if the predictions are unavailable. Use the supplied forecasts alone for the Bosporus. For the Dutch and Venetian primary tide series, test a four-frequency harmonic continuation plus M4 and MS4 after the available forecast ends. Retain its endpoint residual with a one-tidal-day decay for continuity. Require a well-covered 14-day history, no large recent gap and a finite, well-conditioned fit. Use the existing offsets to drive dependent stage stations. Discharge continues by existing solver rules.

Limit the extension to 15 days from the last marine observation to allow one day of publication lag. The public score judges only the next 14 days from actual publication. Reject any comparison that revises observations or prior forecasts. Require an identical timestamp grid and overlapping output within 0.0001 relative tolerance and 0.0001 in native units for flow, level, area, salt and depth on all shared samples. Check every new frame for finite values, physically plausible signs of area, depth and salt, and compare extended extrema with history and the initial two days. Report gate and fallback issues and near-boundary behavior, retaining shorter genuine coverage where checks fail.

The historical boundary tests govern whether a mechanism can enter this private study. A solver stability test does not establish field accuracy or support a rival win. Require a separate review of actual archive capture, worker limits and browser clocks before advancing any extension.

## Measured

Run success, wall time, true forecast horizon, maximum overlapping discrepancy, value ranges and number of invalid fields.

## Results

The isolated tide store appended future predictions for ten US stations with the existing datum conversions. The first Humboldt run stopped because constant discharge was represented by two endpoints more than 72 hours apart. Sampling the declared hold at daily intervals fixed the stop without interpolating through gaps in measured data.

All five US networks, Venice and the Rhine reached 15 days. The Bosporus retained only the provider window of about four days. No tested water field contained nonfinite values or a negative area, depth or salt concentration. All four Rhine barrier closing counts were unchanged.

Of 2,445,952 shared field values, 1,834 exceeded the declared absolute and relative tolerances. Mississippi passed. The number outside tolerance was 4 at the Bosporus, 5 at Humboldt, 89 at Columbia, 35 in New York, 362 in Puget Sound, 11 in Venice and 1,328 on the Rhine. Three boundary and missing-history tests passed.

Most discrepancies were in compressed fields. Three Rhine downstream flows also changed by up to 145.45 m³/s in the final 45 minutes at IJmuiden. Its own sea-level forecast stops 40 minutes before the network's last step. This is a separate handover problem, since flow uses floating fields.

## Physics

Preserving the same end condition matters even when only one boundary has a shorter clock. A fitted extension that starts immediately at that boundary changes the earlier run's final held values.

## Prediction

This checks duration and fidelity, not future accuracy. No extended case has been scored as a published fortnight.

## Decision

Reject the first extension as a release candidate. Test field precision separately and preserve the short-run end condition at IJmuiden before extending the model.

## Limitations

The private forecast uses an outside astronomical forcing product and a synthetic harmonic tail for two regions. High water, extreme storms and multiday salt changes require new measurements.

## Reproduction

Use astronomy.py with the captured database and a new private directory. It appends previously unavailable future NOAA tide predictions only. For a strict replay use the resulting frozen store. Run trial.py with that directory, a region and a unique label for each batch, then run pytest on test_extension.py. The first interrupted attempt is retained separately.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Humboldt control succeeded. The extended run stopped before scoring. The discharge hold encoded one endpoint 360.5 hours beyond the last reading, triggering the 72-hour gap check. Represent the same declared constant tail with daily support after the issue and reject stale observations. Keep all internal observation gap checks.
- 2026-12-31 · Completed the eight-network test. No region was switched to the proposed code.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-network-fortnight-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-network-fortnight-20261231.json)
