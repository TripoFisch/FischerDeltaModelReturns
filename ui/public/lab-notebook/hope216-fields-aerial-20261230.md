# Is this rice-field division visible on independent aerial surveys?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-aerial-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A narrow strip was visible in pre-flood aerial surveys, including two seasons that clear the contrast controls.

## Question

Does high-resolution imagery acquired before the flood show a stable strip or break along the mapped division?

## Method

Check the public USDA NAIP catalog for the fixed UTM strip, limited to 2018 through 2022 for physical layout. Do not retrieve weather, hydrology or any protected verification. Use the original registered line, preserving its endpoints. Select all complete, compatible four-band summer mosaics with acquisition before the target. Read only narrow official image windows extending at most 600 m north or south, with an ephemeral anonymous public link as needed and no saved signatures. Preserve survey registration, date, URL, window and original units.

Require a consistent along-line step in RGB and near infrared or a local strip narrower than 20 m in two or more different acquisitions. Compare paired color and vegetation-index contrasts in 3 m, 10 m and 20 m strips. Use 40 to 500 m parallel control lines, retain raw amplitudes and offset uncertainty without fitting the flood labels. Do not choose a plane from field response.

## Measured

Require 80 percent usable line samples and at least 90 percent of 40 to 500 m translated controls weaker for physical evidence. Compare annual observations, sensor validity, grid and support. Retain secondary conflicting evidence.

## Results

The public 0.6 m aerial images date to 15 July 2018, 17 June 2020 and 21 June 2022. The center ten metres were brighter than neighboring strips by about 25, 15 and 21 digital units. The vegetation index was lower by 0.174, 0.065 and 0.079.

The combined ten-metre strip checks passed in 2018 and 2022. In 2020 the vegetation comparison fell just below the 80 percent consistency test, at about 79.5 percent.

## Physics

The line was visible before the flood. A path, ditch, crop margin or check can have a similar color pattern.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain physical separation as an offline hypothesis. Do not assign an elevation or water transfer from aerial brightness.

## Limitations

Color boundaries can indicate crops, paths, planted margins or a channel. A water-control structure requires separate evidence. NAIP brightness is not absolute radiometry, a surveyed bed or proof of standing water.

Raw brightness is meaningful within an image. Different flights need not share exposure, crop state or exact alignment.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:36:53.394836+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-aerial-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-aerial-20261230.json)
