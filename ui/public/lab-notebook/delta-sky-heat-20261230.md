# What do 14 days of archived weather buy us?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-heat-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The archived weather forecast made water too cold at all six starts. Average error rose from 1.05 to 1.59°C. Extending the weather beyond a week helped a little compared with repeating day seven.

## Question

Does the full weather forecast help the second week more than repeating the last available day of a seven-day forecast?

## Method

Compare archived GFS forcing with the missing-weather fallback, truncating the same run after a week and combining two heat laws.

## Measured

Check the common horizon against actual Delta thermometers and the last reading, with heat and timing controls.

## Results

43,000 matched water temperatures across six starts. With equal weight by gauge then start, root mean square error was 1.051°C with the missing-weather treatment, 1.595 with the river heat law and full weather (A), 1.623 repeating the last available day near day seven (B), and 1.266 with the two heat laws averaged (C). A and B lost all six starts. C won one.

In the second week, errors were 1.112, 1.756, 1.813 and 1.341°C respectively. Forecast A was 1.06 to 1.79°C too cold across starts on average. Turner Cut rose from 1.393 to 2.426°C, while Mallard Island rose from 0.988 to 1.066°C.

On 42,391 readings with a prior thermometer value, holding it scored 0.917°C against 1.031 without forecast weather, 1.570 for A and 1.246 for C. Water and weather overlap stopped at hour 334 at five starts and 332 at the last. Day 14 is partial.

All six control hashes and entire warmups matched. The largest relative heat residual was below 3.7 parts per billion.

## Physics

Atmospheric forcing can change how quickly water loses heat. Dry air, wind and the exchange law are still confounded. The signed errors warrant a separate test.

## Prediction

The river exchange law with archived GFS forcing failed at every station on average. Averaging exchange laws moderated the loss. This compares reconstructed water temperatures, not issued forecasts.

## Decision

Reject direct substitution of these forecasts. Retain the missing-weather fallback and isolate the causes of the cold bias.

## Limitations

Initial weather and hydrology are retrospective, including data retrieved later. Only the six open development dates and the shared target times were used. No claim of an archived Sturgeon forecast.

One weather point and forecast run per start. The seven-day truncation is an internal test, not an evaluation of another provider's water forecast.

## Reproduction

Use the six frozen Delta heat cases and the archived driver from delta-sky-forecast. Make the Delta thermal memory, quality paths and heat study modules available to Python.

Run forcing.py with date key, cases folder, driver.json and output folder for each issue. Run pairing.py with that output and the frozen reference database. The controls require the original input digests.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject direct substitution of these forecasts. Retain the missing-weather fallback and isolate the causes of the cold bias.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-heat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-heat-20261230.json)
