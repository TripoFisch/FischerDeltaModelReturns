# Can satellite-style width extraction recover actual field section widths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-width-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Too few nearly simultaneous sections support a direct width comparison.

## Question

Local image proximity can improve without identifying the measured cross section. How close can the same aerial cutouts come to the field survey width at nearly matching times?

## Method

For all usable signed single-channel surveys, compare absolute width along the original normal and around the projected marker using the primary 2020 or 2022 mask. Inspect dates within seven days of all plausible acquisition dates, then 14 and 31 days as sensitivities. Compare the nearest contiguous interval, the sum of visible wet chords, and the full span including bars. Retain unmatched dates, missing water and transects clipped by image or channel scan bounds. Use continuous width units rather than a location threshold alone. Report the ordinary geometry fit using earlier surveys only at the same observed discharge as a control.

## Measured

Require matched observations at three or more stations in each year and at least 20 supported sections before a transferable claim. Flag every sample potentially subject to a different water stage. Do not turn disconnected water spans into hydraulic width.

## Results

The seven-day match gives two resolved positions in 2020 and one in 2022 from the registered origin. The projected origin gives one in each year.

At 31 days the original gives two and three positions and the projected origin two and six. Neither comparison reaches the registered 20-section gate. All three width definitions and the earlier channel-law control are retained.

## Physics

The interval visible on one summer date may intersect bars, bridges or other channels. A month of stage change makes the wider time match particularly uncertain.

## Prediction

Evidence is too sparse to establish width accuracy at the three-station minimum in both years.

## Decision

Reject inferred width as a hydraulic replacement. Seek dated measurements at the actual section.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-width-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-width-20261229.json)
