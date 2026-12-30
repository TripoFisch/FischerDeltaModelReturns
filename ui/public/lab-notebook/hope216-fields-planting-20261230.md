# Could regional rice planting dates distinguish irrigation from flood recession?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-planting-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Regional planting accelerated between the two May recessions. The state figures cannot identify an individual field delivery.

## Question

Can public weekly California rice progress constrain the seasonal timing of newly supplied field water independently of the satellite labels?

## Method

Use publicly archived USDA National Agricultural Statistics Service Crop Progress reports or the California crop report. Extract California rice percentage planted and emerged where published. Restrict to May optical windows in 2020 to 2023. Use the latest weekly release strictly before the given image date, never a later report for the previous week. Preserve report date, week ending, table, units, status and digest. Restrict acquisition to complete public files of at most two megabytes each. No credentials, account, protected outcomes or large archive.

Require a complete and separately checked California row in the national or state report with known week ending and publication time. Compare current result with the same seasonal progress one year earlier or the supplied five-year average, separately labeled. Skip missing reports and unsupported periods without substituting assumptions.

## Measured

Record number of available pre-image releases, percentage point differences and limits on inferred standing water. The planted fraction is regional timing evidence only. No operating rule, field date or delivery rate may be inferred as fact.

## Results

Nine USDA reports supported ten May images. Each release date was one to seven days before the image. California rows in the text and PDF versions agreed.

On 8, 15 and 22 May 2023 the statewide share of rice planted was 15, 40 and 60 percent. The emerged share was 1, 2 and 15 percent.

## Physics

The interval between planting and emergence is a possible indicator of recent agricultural supply. A rice crop can also be established using different practices.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep this as an adverse seasonal control, without assigning any specific delivery or diversion.

## Limitations

Individual dates and cultivation methods vary by farm and annual crop choice. Emergence need not imply standing water. Field use maps can be revised after the observation.

These percentages describe all California rice. A later statewide release can cover a survey week that predates the target, so only releases already issued are used.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:48:15.462889+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-planting-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-planting-20261230.json)
