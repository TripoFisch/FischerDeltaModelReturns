# Can a thermometer supply the daily and tidal cycles missing from a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-waves-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Repeating the prior daily temperature rhythm helped more than a smoothed forecast alone. Adding a tidal rhythm did not improve the average over the daily rhythm.

## Question

Can modelled changes in the daily mean be combined with separate temperature cycles from measured water?

## Method

Separate a 25-hour running mean from the simulated trace and predict the faster variations from the preceding seven days of thermometer readings.

## Measured

Matched water temperatures through 332 or 334 hours and daily temperature range errors on the same observation support.

## Results

All 39 prior weeks passed the support test, with 664 to 672 measurements each. Median fitted amplitudes were 0.199 °C for a solar day and 0.082 °C for 745 minutes. No history lacked a day or failed the conditioning limit.

Both rhythms scored 0.611 °C across 50,345 quarter hours averaged by station and start. The daily rhythm alone scored 0.610, the slow trend alone 0.630, the original change 0.616 and holding 0.847 °C.

Day one scored 0.232 °C with both cycles, 0.230 with the daily cycle and 0.265 with the slow trend, against 0.259 held. Both cycles beat the original change forecast overall on every date, but lost on the partial last day, 0.742 against 0.731 °C.

Mean Rio Vista error was 0.587 °C against 0.486 for travel and weather. On September 18 both cycles scored 0.687 against the original fallback's 0.221 °C.

The green range classification had 32 false inclusions and 38 false exclusions, for 17.8% balanced error against 17.2% held. Only one start supplied observations outside the white range.

## Physics

Daily heating produced a larger fitted oscillation than the semidiurnal clock at the median station and date. A week cannot resolve neighboring tidal constituents or identify the forcing uniquely.

## Prediction

A clear first-day improvement coexists with a mean Rio Vista loss of 20.8% against travel and weather. The average advantage over the earlier change forecast was under 0.005 °C.

## Decision

Do not replace the temperature calculation with fitted cycles. Investigate slower changes in the supplied water.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The decomposition describes a gauge. The same frequencies can represent different processes at different stations. The temperature bands cannot establish fish behavior.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Do not replace the temperature calculation with fitted cycles. Investigate slower changes in the supplied water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-waves-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-waves-20261230.json)
