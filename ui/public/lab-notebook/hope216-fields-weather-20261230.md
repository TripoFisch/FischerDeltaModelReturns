# Could nearby rainfall or evaporation explain residual field water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-weather-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Measured evaporative demand changed sharply between the February and May recessions.

## Question

Is there measured rainfall, temperature and pan evaporation close enough in time to bound a separate isolated-field water balance?

## Method

Use NOAA GHCN daily observations at Davis 2 WSW Experimental Farm USC00042294, only January to May 2017 to 2023. Request public daily summary subsets in metric units with observation time and quality attributes. No credentials or records for other dates. Verify station, coordinates, distances, values, units, duplicate days and clean flags. Omit missing fields. Never convert a missing observation into zero.

Compare paired seven, fourteen and twenty-eight preceding complete day precipitation and evaporation totals to the conditional field storage scale of 0.12 m from the earlier work. Exclude the target date and any observation assigned to the following day. A complete-window sensitivity can estimate reference evaporation by temperature extremes and day length only where both exist. Keep measured and derived rates distinct. Do not use a weather estimate to replace a missing official reading in a verified window.

## Measured

Report date coverage on previous and unopened images using sensor metadata only. Include cumulative precipitation and evaporation by date where supported and the share of windows lacking each quantity. The time cutoff is the last fully elapsed local calendar day before the image.

## Results

The Davis 2 WSW station lies 18.2 km from the study location. Across seven January-to-May periods, 1,051 precipitation readings, 1,025 pan readings and 1,038 daily temperature pairs passed the checks. The unit test used a separate five-day US-unit request.

Continuous pan coverage through the previous 28 days was available on nine familiar and ten candidate dates. In the two weeks before 13 February 2023, measured precipitation minus pan evaporation was minus 15.4 mm. Before 24 May the difference was minus 109.9 mm.

## Physics

An isolated shallow pocket can persist for longer in cool weather than in late spring. The station cannot measure seepage through the field or the actual water supply.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use measured demand as a diagnostic and keep temperature-derived demand independent. Do not substitute estimated weather in a measured interval.

## Limitations

The station is away from the farm. Reported pan evaporation and temperature-based reference evaporation need not equal wet vegetation or pond evaporation. This is independent weather support and does not reveal an irrigation schedule.

Recorded observation times are in the morning. The daily support ends before the overpass date and can omit a full day of recent conditions.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:46:39.339572+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-weather-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-weather-20261230.json)
