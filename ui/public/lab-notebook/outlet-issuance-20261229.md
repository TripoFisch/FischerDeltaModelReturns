# Can a deliberately stale daily flow estimate still beat holding steady?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-issuance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Holding the last eligible DTO beat three alternative forecasts on the 895 historical launch dates. A three-day median looked better only on selected subsets.

## Question

Can learning the shape of earlier rises and recessions from prior public outflow estimates help anticipate the next fourteen daily balances, even with uncertain reporting delays?

## Method

Stage an issue every day at midnight fixed Pacific standard time, with leads 1–14 denoting the new day and the following thirteen calendar days. Require all fourteen target dates inside the same study year and at least 28 days of complete input before the oldest assumed cutoff. Use the same dates for every candidate. Use only archived DTO at the forecast step. Exclude the day in progress, plus two extra days in the principal panel. Repeat allowing no extra delay and seven extra days. Compare the last eligible DTO to a trailing three-day median and a five-day median pairwise slope damped over a two-day exponential time scale. Include the forecast evolution over the assumed additional delay.

High-risk test. Predict using up to nine similar complete historical hydrographs from the already observed DTO record. Describe the last fortnight by its signed level and scaled shape. Use absolute median magnitude at least 1 m³/s as scale, squared difference of normalized fortnightly paths plus squared relative scale difference, then the median normalized future departure from the last value across the nine closest cases. Multiply by the issue scale and add the last issue value. Use no later DTO and no dated target, station identity, review or calendar fit. No analogue may extend into the issue’s most recent fortnight. If fewer than nine are available, retain the holding forecast and count it. Keep signed estimates including negative ones.

Make revised daily Dayflow the principal target. Compare on the same days to DTO itself as an auxiliary series. Show the separately qualified four-station discharge sensitivity on complete fourteen-day windows only, clean and fixed-clock. The latter is a centered filter and shares data for adjacent days. Never use it as a predictor. Each target has its own denominator. Reject incomplete days, gaps or unauthorized sources instead of inferring values. Record the initial fallback periods and the actual last admissible reading. Perturb every future DTO on selected launches and check prediction identity before reporting.

## Measured

Record bias, mean absolute error, RMS, absolute-error wins, ties and losses, win and loss margins and sign changes on matched dates by lead and year. Report 14-day-average discharge errors, non-overlapping issue checks and a 28-day block resampling interval for paired squared-error changes. Block sampling is a dependence diagnostic only.

To warrant another experiment require lower Dayflow RMS and mean absolute error across all targets of the two-day lag run, lower Dayflow RMS on disjoint launches, no annual Dayflow RMS increase above two percent, no more than five percent RMS increase on either other reporting delay or on matched four-station windows when at least 28 launches exist. Include the day-fourteen score regardless. Do not promote any forecast without genuine release times and new forecast cases.

## Results

At an assumed two additional days of reporting delay the pooled Dayflow RMS error was 523.66 m³/s for holding, 540.65 for the median, 565.75 for damped trend and 582.41 for nine analogues. On day fourteen alone the corresponding errors were 641.93, 657.6, 676.7 and 742.2.

The analogue reached 667.1 against 701.0 in 2023 then deteriorated to 716.5 against 491.2 in 2024. Nineteen initial launches in 2021 lacked nine historical analogues and fell back to persistence. Ninety withheld-future perturbations left predictions unchanged.

On 65 disjoint launches the median reached 490.3 versus 538.7 m³/s for holding. On 30 complete proxy windows it reached 345.68 versus 355.53. Those gains did not survive the pooled and annual checks.

## Physics

A local rise, recession or prior hydrograph alone need not identify future rain, withdrawals and storage changes.

## Prediction

All three candidates failed the full preregistered comparison against persistence. Historical issue times were simulated.

## Decision

Reject the three standalone replacements. Test a passive drainage mechanism and forecast weights estimated only from earlier eligible outcomes.

## Limitations

The public archive has no issuance history. A past observation can have been revised later. These are retrospective simulated launches. A reviewed freshwater balance and filtered tidal discharge answer different questions. This analysis tests one boundary input, not the complete salinity, tide or biological forecast.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the three standalone replacements. Test a passive drainage mechanism and forecast weights estimated only from earlier eligible outcomes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-issuance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-issuance-20261229.json)
