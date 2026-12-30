# Can a forecast of temperature change better flag days outside the observed ranges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-fish-change-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Anchoring predicted changes to a recent temperature cycle reduced daily errors. The simplest cycle average still made fewer mistakes at the green range boundary.

## Question

Does anchoring the forecast to the last measured tidal day help the daily temperature and the range classifications?

## Method

Compare a full prior cycle, forecast changes from the first predicted cycle and a correction that fades with separately measured heat sensitivity.

## Measured

Matched daily means, thermal range errors, coverage, week-two performance and transfer across starts.

## Results

All 39 eligible station and date pairs retained 514 matched days. The primary correction faded with modeled heat memory. It scored 0.718 °C daily root mean square error against 0.872 °C for travel and weather alone and 0.902 °C for holding the last reading.

The fading correction beat travel and weather seven times but beat holding only four times. Without October 18 it trailed holding by 0.041 °C.

Keeping the full offset scored 0.660 °C overall, 0.778 °C during week two and 0.845 °C on the partial last day. Holding scored 1.074 °C during week two and 1.275 °C on the last day.

Green range balanced error was 28.6% with fading memory, 35.1% for travel and weather, and 17.2% for holding. The full offset put 32 days inside in error and 38 outside in error, scoring 17.8%.

A constant prior cycle scored 0.989 °C but only 13.7% balanced range error, with 29 false inclusions and 16 false exclusions. The white range still had only ten observed exceptions from one start.

## Physics

Modeled loss of a temperature perturbation need not be the same as loss of a persistent bias in heat supply. A thermometer correction does not alter the heat carried downstream.

## Prediction

The primary method missed the date and range safeguards. The persistent offset merits a check on native readings to separate true improvement from daily smoothing.

## Decision

Leave the heat solver and fish guidance unchanged. Test the persistent offset on the original quarter hours.

## Limitations

Seven historical development starts, six thermometers and incomplete final days. Later retrievals and reconstructed water flows prevent an issued forecast claim. No reserved verification dates were used.

The first predicted cycle is available from the replay without later thermometer readings, but centering on it can suppress a genuine overnight weather change. These temperature bands do not test fish behavior.

## Reproduction

Use the linked replay guide and the frozen input digests. The five consistency tests use synthetic inputs and aggregate tables. Full reproduction requires the reference archive.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Leave the heat solver and fish guidance unchanged. Test the persistent offset on the original quarter hours.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-fish-change-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-fish-change-20261230.json)
