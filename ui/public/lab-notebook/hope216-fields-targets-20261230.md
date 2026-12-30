# Which unused dates can test the field-storage hypothesis?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-targets-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Twenty-four unused satellite dates met the predeclared ordinary-flow selection on station and catalog evidence.

## Question

Can we preselect ordinary flows with existing gauge data, geographically independent field visibility and measurable hydraulic exposure?

## Method

Use only previous CDEC and Sentinel-2 metadata and selected public stage history. Restrict to unscored low-flow candidates excluded solely by the acquisition cap in 2020 through 2023. Keep the first study exclusions, original optical footprint and cloud screen. Do not reuse Landsat-comparison dates. Exclude missing station brackets and unsupported offsets before opening images. Separate years before and after the 2023 flood. These are retrospective diagnostic inputs, not forecasts.

Select no more than six attempts in each of 2020 to 2023. Include every eligible 2023 low date within the cap. In other years prefer separate months, then lowest cloud, then earliest date. Collect only missing public station history for the preceding 28 days back to January of that year. No protected data. Retain all failed coverage and do not replace unsupported dates. Store no raw observations in the repository.

## Measured

Report distinct windows, time shared with previous work, flows, 28 day coverage and estimated activation opportunities. Require eight later usable optical dates and two seasons for an ordinary-flow conclusion. Require two different overtopping episodes to speak to gate operation. Keep any method selection separate from these image outcomes.

## Results

The earlier cap had left 47 eligible low-flow dates. Six per year were selected from 2020 to 2023. None reused a Landsat comparison date. The nearest selected image to prior work was five days apart.

Sixteen new station windows supplied 26,929 accepted readings. Twenty dates support a full 28-day window under the registered timing rule. All six 2023 dates had a previous high stage. On 8 February, 19 May and 29 May the current stage was below the shelf.

## Physics

Measured local stage constrains the time at which a field could retain water. The station does not measure each outlet.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep all 24 opportunities and all failed optical coverage checks. No replacement dates.

## Limitations

These are unused dates in a previously examined public history. A repeat satellite shares physical conditions with adjacent dates. No broad flood forecast or operational reach is validated.

These are separate overpasses in the same previously studied seasons. Hydraulic exposure is shared across several dates and is conditional on the original vertical reference.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:39:51.016976+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-targets-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-targets-20261230.json)
