# Cross-checking Tom Paine’s surface pattern from the air and orbit

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-mosaics-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Two independent aerial mosaics showed large differences along Tom Paine, but no pair of reaches kept the same strong contrast after the predeclared sensitivity checks.

## Question

Can two separate air-photo mosaics and a public satellite image show a reproducible difference between the reaches?

## Method

Repeat the fixed DWR center and lateral profiles on the two NAIP acquisitions. Check the head, middle and end of reach 185 against the available satellite bands.

## Measured

Physical coverage and fixed visible-green classifications with offset and threshold checks. Report the water index separately.

## Results

All 22 bounded image requests succeeded, 11 per year. The ten channels from 185 to 194 each had enough supported center points in both years for all 45 pairwise comparisons. None retained the required spread and sign over both years, thresholds and offsets.

At the middle threshold the visible-green share on the 185 centerline was 28.7% in 2020 and 28.4% in 2022. On 192 it was 90.2% and 66.5%. The apparent between-channel advantage reversed by up to 1.3 percentage points on the central axis at another threshold. This is a color test, not measured plant cover.

Within 185 the middle third gave 13.2% and 8.8% visible green in the aerial images. The head gave 58.7% and 35.9%. The last third changed from 14.1% to 40.2%.

The July 22, 2024 Sentinel-2 scene supplied 150 distinct 10 m cells along the same axis. The visible composite classified over 90% of each third as green. Without an additional scale offset, mean green-minus-near-infrared indices were −0.747, −0.779 and −0.826. Applying the catalog’s alternative −0.1 offset left only one physically nonnegative pair. These images do not separate floating and submerged plants or the bank’s contribution.

## Physics

Color, season, substrate, shadows and sensor size can all move the comparison. The mapped variability warrants field checks but cannot identify the local drag law or a year-round friction value.

## Prediction

There was no hydraulic or gauge response in this independent map test.

## Decision

Preserve the existing resistance setting. Do not infer a numerical drag correction from uncalibrated aerial color or use an unverified satellite offset.

## Limitations

The dates, image resolution and color balance differ. Neither sensor reveals stem density or gives a calibrated hydraulic coefficient.

## Reproduction

Run tp_cover_mosaics.py fetch with the published CDFW services, then tp_cover_mosaics.py evaluate offline with the prior three verified Sentinel bands. The statistics use the DWR axis in NAD83 UTM 10N and the Sentinel image in WGS84 UTM 10N. The data receipts and no raw tiles are included.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Recorded complete paired aerial coverage, satellite scale checks and all negative contrast tests without changing channel resistance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-mosaics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-mosaics-20261229.json)
