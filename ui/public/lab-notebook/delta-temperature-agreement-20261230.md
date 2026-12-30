# Are predicted temperature changes more reliable when two model runs agree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-agreement-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Reducing the forecast change when two simulations disagreed lowered average temperature error to 0.580 °C, about 32% below holding. Nearly every safeguard passed. The September Rio Vista check still failed.

## Question

Does discounting a weak temperature trend when weather inputs disagree help more than the previous thermometer and water corrections?

## Method

Weight the slow change by its strength relative to disagreement between simulations. Compare agreement in magnitude and agreement in sign, with recent water temperature as a control.

## Measured

Paired errors by station and elapsed day, temperature range classifications, signal weights and adverse changes.

## Results

On 50,345 matched readings, equal station and start error was 0.580 °C against 0.589 for the starting-water rule, 0.612 for the linear transition, 0.772 for travel and weather, and 0.847 for holding. The new estimate beat holding five times and travel and weather six times. Omitting any date preserved at least 0.144 °C improvement over holding.

The first day scored 0.247 °C against 0.259 held. Week two scored 0.656 against 0.965 held. The partial last day improved from 0.788 with only the water adjustment to 0.770 °C, still above 0.731 with the linear transition.

Turner Cut improved from 0.403 to 0.355 °C against the starting-water rule. Holland Cut deteriorated from 0.639 to 0.684 °C. Mean Rio Vista error reached 0.495 °C against 0.486 for travel and weather. On September 18 the new method scored 0.345 against 0.221 °C for fallback.

Removing replacement scored 0.617 °C. Keeping only a common change of the same sign scored 0.618 and beat holding on all seven starts. A fixed prior cycle after handoff scored 0.948 °C.

The primary method scored 17.7% balanced error on the green range. The shared change scored 13.8%, fixed cycle 13.6% and holding 17.2%. Away from either edge by over 0.3 °C, holding still led at 7.7%. White range evidence was sparse.

## Physics

The two simulations differ in weather and starting heat. Their disagreement offers a way to moderate a weak trend, but shared errors can still survive.

## Prediction

The errors stayed within the mean station and lead limits against travel and holding. The September result exceeded the separate fallback limit at Rio Vista by a wide margin.

## Decision

Keep this as a research comparator. Measure temperature errors where water enters the Delta before changing any forecast.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The weight is an uncalibrated sensitivity measure. The observed prior temperatures were backfilled. This does not demonstrate operational skill or a change in fish distribution.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep this as a research comparator. Measure temperature errors where water enters the Delta before changing any forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-agreement-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-agreement-20261230.json)
