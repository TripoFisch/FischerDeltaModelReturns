# Does the measured water footprint support separate heating surfaces?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-geometry-20261229.html) · Feather heat · 2026-12-29 · completed

Connected water from FOW toward Gridley covered about 0.39 km² in two 2022 satellite scenes.

## Question

A narrow low-flow channel joins an outlet from a broad shallow basin. What can the training-date imagery actually tell us about solar contact?

## Method

Use only the existing two training-period Sentinel-2 acquisitions and the previously inspected orthophoto, with official facility geometry as context. Measure visible connected water area within fixed, disclosed channel and reservoir windows and check sensitivity to greener versus near-infrared contrast, scene-classified water, and vegetation or shore margins. Preserve the failure if none of the existing windows spans the feature. Use published basin dimensions separately.

## Measured

Do not infer bed depth or water routes from a single image. Disclose cloud, crop, coordinate and apparent-bank sensitivity. No coefficient tuning or forecast verdict from this check.

## Results

The largest water component from green versus near-infrared contrast measured 0.3848 and 0.3949 km² in the lower window.

The upper windows had disconnected water patches. The apparent offset near the riffle reached roughly 98 metres. The crop also clipped the reservoir.

## Physics

A stable surface footprint supports a heat-exchange sensitivity. Neither a disconnected pixel nor a station offset proves a dry channel.

## Prediction

No direct forecast comparison here. The radiation study tests the footprint and alternatives.

## Decision

Keep only the lower footprint as an image-supported scale. Use disclosed scenarios elsewhere.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-geometry-20261229.json)
