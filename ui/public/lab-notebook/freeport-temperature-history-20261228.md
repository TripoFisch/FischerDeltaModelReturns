# Is a single event driving the apparent heat gain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-temperature-history-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

One Freeport start explains the apparent temperature gain.

## Question

Freeport accounts for the entire net improvement from a 25-hour median. Is this daily warming, a bad timestamp, or an unusual event?

## Method

Using annualheat.npz trace the contribution of each Freeport issue to squared error, raw readings in the preceding 168 hours, completeness, repeat values, largest adjacent hourly jump and persistence after issue. Compare the two nearby upstream river inputs and Rio Vista on exactly the same timestamps. Use measurements only, allowing different response times. Flag issues with missing runs, an isolated jump above 2°C and immediate recovery, or 12 or more identical hourly values. Retain the observations in every reported score.

## Measured

Do not declare a bad instrument from model residuals. Require consistent timing, independent metadata or neighboring evidence to attribute a fault. Report sensitivity omitting only the single most influential issue as a diagnostic.

## Results

On July 15 the improvement in summed daily squared error was 2,329.26°C². All remaining Freeport starts together became worse by 11.23°C².

The recent series stayed at 6.39°C for 17 hourly values. The earlier reading was 21.11°C and the recovered reading was 21.50°C.

## Physics

A repeated abrupt change raises a data-quality question without identifying a physical cause.

## Prediction

A one-event gain is insufficient evidence for general smoothing.

## Decision

Keep the original readings and investigate independent thermometers.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the original readings and investigate independent thermometers.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-temperature-history-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-temperature-history-20261228.json)
