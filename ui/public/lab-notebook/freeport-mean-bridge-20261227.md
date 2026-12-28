# Can two complete tides meet at the Freeport boundary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-mean-bridge-20261227.html) · River budgets and transport · 2026-12-27 · completed

Joining two complete means removed the artificial pulse in all 25 synthetic issue phases with both tidal and mean-only forecasts.

## Question

Can a join between complete observed and forecast mean flows prevent a tide leaking into freshwater while preserving a true trend?

## Method

Retain only complete-window time spans on each side of issue. Use the existing minimum sample fraction within the measured history, require contiguous forecast support, and interpolate between adjacent supported 25-hour mean centres across the join. Never take future observations. Compare providers with no tide and with the same tide, along with an ongoing linear trend and a changing forecast.

## Measured

Use the original 25-phase constant tests and a synthetic continuous ramp. Check identity through the supported linear portion, no tidal contamination, rejected short or gappy forecasts and unchanged unrelated raw forecasts. Report the first and last represented centres and peak phase error.

## Results

Joining two complete means removed the artificial pulse in all 25 synthetic issue phases with both tidal and mean-only forecasts.

A continuous trend passed to within floating point precision on the supported centres. The trial refused an incomplete first forecast window and an unsupported measurement history.

## Physics

Independent means prevent the final observed tidal phase from setting a freshwater offset. Full support ends before the final forecast sample.

## Prediction

Synthetic results alone cannot show whether the provider forecast starts from the right flow or how this affects the branches.

## Decision

Keep this trial out of the operational provider path until a matched provider archive and a changing-flow test are available.

## Limitations

The synthetic forecast has known semantics. The actual Freeport issue inputs were unavailable.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep this trial out of the operational provider path until a matched provider archive and a changing-flow test are available.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-mean-bridge-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-mean-bridge-20261227.json)
