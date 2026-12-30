# Does matching the weather and observation clocks improve water heat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-clock-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Correcting the weather time improved the first day of measured air at all 24 available station and date pairs. Water errors rose by 0.0011 °C overall. The small opposite responses warrant checking local heat exchange.

## Question

Does the air timing repair survive the heat budget and transport?

## Method

Use the forecast air valid at issue rather than a later target to calculate the weather adjustment. Separate the interpolation and drainage pathways.

## Measured

Checked weather times, energy and paired temperature errors at the six interior gauges.

## Results

For six starts the earlier air adjustment had compared a measurement with a forecast valid one hour later. It was three hours later on November 19. Matching the forecast time lowered the first day's mean air input by 0.30 to 0.37 °C in the first six cases and raised it by 0.13 °C in the last.

All 21 new water integrations retained the full prior channel temperatures through issue. The seven L control digests matched the earlier weather experiment. The maximum relative heat mismatch was below four parts per billion.

Across 50,954 readings the earlier L error was 0.86964 °C. With aligned air it reached 0.87078. The version correcting only the offset scored 0.87079 and leaving drainage unchanged scored 0.87068 °C. November 19 was the only improved start in the primary test.

First-day error moved from 0.8716 to 0.8742 °C. Western means improved, but Turner Cut rose from 1.1172 to 1.1224 °C. Rio Vista on September 18 scored 0.5086 against 0.2208 °C under fallback.

The common 50,345 readings gave 0.8724 °C with aligned air versus 0.8469 °C holding the earlier measurement.

## Physics

A simultaneous air comparison avoids attributing part of the next hour's temperature change to the initial weather bias. Better air inputs can expose compensating errors in surface heat or upstream supply.

## Prediction

The small water differences did not pass the independent water criteria. The first-day air results are reported separately in the station experiment.

## Decision

Keep the time correction in the research weather driver only. Investigate heat exchange separately before moving it into an operational water calculation.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

A single numerical weather point serves the whole Delta. The temperature changes are too small to establish field accuracy to the precision printed here.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the time correction in the research weather driver only. Investigate heat exchange separately before moving it into an operational water calculation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-clock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-clock-20261230.json)
