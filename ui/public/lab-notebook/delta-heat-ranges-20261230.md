# How often does the day's water temperature fall inside each fishing range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-ranges-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Daily water temperatures fell outside the green sturgeon range on 21 of 263 station-days. They all came from just two starts. There were no outside days for white sturgeon.

## Question

Can the spread in earlier daily temperature errors help flag when a forecast is near a configured fishing temperature boundary?

## Method

Carry previous signed daily water errors into each model's next forecast. Compare predicted probabilities with the resulting daily temperature range membership, using the two fixed Sturgeon settings.

## Measured

Check observed temperatures at the same sites, dates and leads, compare the forecast with a held thermometer and the fallback, and disclose uncommon events and sensitivity to the boundary.

## Results

For the green range the mean squared probability error dropped from 0.0608 for direct temperature calls to 0.0529 with partial pooling and 0.0516 with regional pooling. Holding the last temperature scored 0.0798.

Only October 3 improved against direct calls. Regional probabilities put 15 outside days inside and seven inside days outside at the 50% threshold. Direct calls missed 16 outside days and no inside days.

Removing days within 0.3 °C of either boundary left 14 outside days on one start. None of the 18 eligible partial last days was outside either range.

## Physics

The daily temperature is a thermometer average. Fish can move and encounter other temperatures and water conditions. No catches or detections were measured.

## Prediction

The best average probability score depended on one event. For the wider range there is no evidence about how the methods detect days outside it.

## Decision

Do not use these probabilities as fishing guidance. Seek additional seasons with observed crossings of both range boundaries.

## Limitations

Four related development starts from October and November 2026 use reconstructed hydraulics. All earlier training readings have late or unconfirmed retrieval times. These historical calculations cannot establish operational reliability.

The autumn sample has few crossings. Configured ranges serve as diagnostic thresholds only.

## Reproduction

Use the comparison guide from the project root. The checks work with the committed reports. Reproduction from measurements requires the verified private archives.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Do not use these probabilities as fishing guidance. Seek additional seasons with observed crossings of both range boundaries.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-ranges-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-ranges-20261230.json)
