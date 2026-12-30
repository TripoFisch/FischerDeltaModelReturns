# How much does light wind matter for Delta water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Weather held constant through a cooling spell accounted for more of the November error than changing the wind law alone.

## Question

Does the fixed evaporation rate in calm air cool channels too rapidly?

## Method

Replace only turbulent heat exchange and retain the radiative balance, then separately restore daily variation in missing weather.

## Measured

Check channel temperature at the six configured sites, including missing readings, bias and errors by lead. Compare with persistence and the original surface law.

## Results

On the November 19 replay the original temperature had a pooled root mean square error of 2.174 °C across 6,571 matches. Holding the most recent temperature scored 1.094 °C. Changing the turbulent coefficients alone produced 1.527 °C for the neutral law and 1.535 °C for the lake law.

The original heat law with a daily weather pattern from the preceding week scored 0.573 °C. The mean station error fell from 1.493 to 0.532 °C in the first week and from 2.555 to 0.610 °C thereafter. All six sites improved in the latter interval.

The combined neutral law and weekly pattern scored 0.557 °C when pooled. It lost the first-week selection to the weekly pattern alone.

## Physics

The alternative transfer laws reduce cooling in weak winds but omit a free-convection contribution at zero wind. This test cannot uniquely identify a heat-transfer coefficient.

## Prediction

The weekly pattern passed the November split. Five earlier replays in the transfer experiment subsequently ruled out using that pattern alone.

## Decision

Keep the individual mechanisms in the experiment. Test the selected pattern on multiple dates before changing any default.

## Limitations

This replay extends historical weather without an agency forecast. All three laws use the same hydraulic trajectory.

Retrospective hydraulic inputs and later measurement retrievals limit this to development testing. No reserved forecast period was opened.

## Reproduction

Start with the development bundle and the separate verification archive. The attached replay instructions specify the commands, origin times, filters and summary files.

## Record history

- 2026-12-30 · Registered before candidate evaluation.
- 2026-12-30 · Completed the registered comparison and recorded the results. Keep the individual mechanisms in the experiment. Test the selected pattern on multiple dates before changing any default.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-transfer-20261230.json)
