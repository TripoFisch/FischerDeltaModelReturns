# Which historical field controls can physically limit retained water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-policy-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The earlier images favor limited retention over blanket flooding, but one day supplied every net binary gain.

## Question

Does restricting storage to land with repeated prior rice use prevent the widespread false flooding found on the unpartitioned shelf?

## Method

Use only 26 previously studied images under the original coverage and vertical reference. Preserve the independent prior graph exactly, including the original omitted-year controls used for earlier exploratory data. Keep modeled water and all cells in the main canal corridor unchanged. Outside the corridor, restrict additions to unambiguously mapped shelf cells on fields with rice in at least two earlier DWR maps. Where no earlier maps exist, do not use a later map as an operational input. Disclose retrospective revisions.

Primary method uses 0.12 m maximum depth and measured pan after river filling, never an added hydraulic volume in the model. Test temperature sensitivity, a 0.50 m depth, a 14-day linear and square-root drawdown, a closed store, immediate drainage and separate rain-only filling. Distinguish one earlier rice year and the whole outside shelf from the repeated-use gate. Never select a model on the new dates. Treat unresolved, missing, currently high or unsupported conditions as an unchanged reference, tracking how often that happens.

Test the high-risk idea of a second surface supply using only the prior published California fraction planted minus emerged for recent rice. Apply that fraction to the still uncovered share of prior rice area, avoiding duplicate area. Compare against crop history alone, separate annual planting progress, and an unrestricted calendar. This is a coverage sensitivity, not measured irrigation. Report if a state timing signal simply moves the error to dry fields.

## Measured

Report paired overprediction among dry, missed water among wet, overlap, binary errors and mean squared fractional score on the reach, original contact study fields and all other fields. Keep both spectral indicators. Record per-date regressions, unchanged days and support. Compare removing the largest improvement.

## Results

Over the 26 familiar images the graph made 48,198 near-infrared mistakes. The pan calculation made 45,305. Away from the chosen fields the count fell from 34,735 to 33,508. The shortwave count fell from 36,430 to 32,215.

On 13 February 2023 missed water fell from 7,402 to 3,343. False wet rose from zero to 1,166. Removing this date erased the near-infrared binary gain.

Applying the same fraction to the whole shelf led to 158,354 near-infrared errors. The state planting signal alone gave 51,919 and its union with retained field water gave 48,266. Neither improved the reference.

## Physics

Field limits and atmospheric demand can describe a smaller wet footprint than uniform impoundment. Supply inferred from regional crop progress still covers dry land.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the primary method and all alternatives frozen for new observations. The earlier single-date gain is insufficient to change the shoreline.

## Limitations

The only water state supported directly by these calculations is a hypothetical storage envelope. Crop and field boundaries are retrospective and measured discharge cannot establish an individual delivery.

The development images already exposed the missed patch. The exercise tests reproducibility and failure modes rather than independent skill.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:50:35.781062+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-policy-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-policy-20261230.json)
