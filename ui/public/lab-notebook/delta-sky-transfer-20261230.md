# Does the local weather cycle hold up on another Delta date?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-transfer-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Local humidity and clouds helped the eastern Delta again but hurt all three western thermometers. Across seven starts the new method now trails holding the last reading, 0.871 versus 0.847°C.

## Question

Does the frozen weekly cloud and humidity method beat the existing fallback and the last thermometer reading on September 18?

## Method

Test one further forecast cycle with the same physical laws and two single-input comparisons. Retain earlier results without refitting.

## Measured

Shared gauge support, temperature errors, energy balances and sensitivity to omitting any date.

## Results

September 18 supplied 7,954 matched temperatures through hour 334. Equal-gauge root mean square error was 0.921°C for the fallback, 1.498 for the river law with full forecasts, 1.127 for the mixed law, 0.901 with local cycles and 0.425 for the last reading.

The apparent average gain hid a split. At Holland Cut, Old River Highway 4 and Turner Cut, errors fell from 1.265, 1.494 and 1.668°C to 0.857, 1.003 and 1.180°C. At Mallard Island, Rio Vista and BDL, they rose from 0.449, 0.221 and 0.430°C to 0.878, 0.510 and 0.976°C.

Changing just cloud cover gave 0.991°C and changing just dew point gave 0.917°C. In week two the local cycles scored 0.882°C, the fallback 0.898 and holding 0.444. All six warmup arrays were identical. The original control was reproduced and all relative heat residuals were under 1.2 parts per billion.

Across all seven starts the fallback scored 1.032°C and the local cycles 0.870°C. Restricting the comparison to records with a prior reading gave 1.015°C and 0.871°C, against 0.847°C for holding. Only three starts beat holding and omitting a start could change the sign.

## Physics

The three eastern and three western thermometers responded differently to the same regional forcing. Local weather, exchange with the Bay and source-water temperature remain plausible explanations. This result cannot distinguish them.

## Prediction

The overall temperature error fell slightly on the extra date. Both station limits failed, and the persistence comparison failed. No issued water forecast was evaluated.

## Decision

Withhold the uniform weather substitution. Investigate independent local weather and source-water heat transport across the network. Do not switch methods by gauge identity.

## Limitations

The seventh weather driver was new for this method. Earlier work had already measured fallback performance on this water period. All seven cases remain development replays.

The weather forecast met the availability requirement. Water and earlier station inputs remain retrospective. Comparisons stop at hour 334.

## Reproduction

Use the thermal study README and add delta_travel_heat_20261230 to the module path. Run transfer.py three times with reference, forecast and single as the first argument, followed by the September control folder, the private September driver and a fresh common output directory.

Run transfer.py assess with that output folder and the frozen verification database. The seven-date check reads local.json unchanged.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Withhold the uniform weather substitution. Investigate independent local weather and source-water heat transport across the network. Do not switch methods by gauge identity.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-transfer-20261230.json)
