# Does spatial weather improve forecasts of temperature change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-space-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Spatial weather improved the physical simulation. It did not improve the earlier estimate of temperature change once the local correction was applied.

## Question

Do two previous gains survive when the changes in water temperature use different weather across the Delta?

## Method

Combine the earlier weather maps with the measured cycle, model disagreement and starting-water signal. Keep the original transport runs and compare at the same thermometer times.

## Measured

Native errors, dates, elapsed days, stations and the two temperature ranges.

## Results

Over 50,345 readings, the inverse-square weather run lowered average root mean square error from 0.772 to 0.742 °C before the correction. With the correction the result went from 0.580 to 0.586 °C. Removing August increased the loss from 0.006 to 0.012 °C.

First-day error with inverse-square weather and the correction was 0.247 °C against 0.259 held. The second week scored 0.662 against 0.965 held. The adjusted estimate won only four of seven starts against holding. It beat the unadjusted version of the same weather run on six, with a 5.5% loss at Rio Vista on average.

Inverse-distance and nearest weather scored 0.583 and 0.593 °C after correction. Excluding paired restart temperatures scored 0.675 °C. The nearest estimate scored 0.337 at Rio Vista on September 18, still above fallback's 0.221 °C.

On 514 site-days, the inverse-square correction scored 16.2% balanced error for the green range, versus 17.2% held. Excluding readings close to the edges reversed that advantage, 10.0% versus 7.7%. The white range had only ten outside days on a single start.

## Physics

Correcting for local water temperature and changing the spatial weather field can alter the same forecast error. Separate gains do not have to add together.

## Prediction

The average loss was small but survived omission of August. No combined arm passed the special September test or won five dates against holding.

## Decision

Keep the physical weather findings separate from the gauge adjustment. Do not deploy the combined estimate.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The paired restart removes two thermometer updates from the water model. The later local estimate still requires observations from the target gauge. Neither temperature range measures fish response.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the physical weather findings separate from the gauge adjustment. Do not deploy the combined estimate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-space-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-space-20261230.json)
