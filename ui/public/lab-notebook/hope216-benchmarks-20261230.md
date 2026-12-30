# Did a field survey actually measure the ground inside New Hope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-benchmarks-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Three independent survey checks are in the county district. All three fall outside the current hydraulic footprint.

## Question

Do independently measured ground checkpoints in the 2017 Delta survey support the elevations used to locate the wet margin?

## Method

Read only the publicly listed independent check and control point tables or survey reports from the NOAA-hosted 2017 California Delta lidar collection. If needed, use public levee profile data for context and record their survey lineage. Keep raw files off the public site.

Distinguish adjusted calibration points from withheld validation points. Check units, geography and elevation datum against the report. Report distances to New Hope and the nearest low cell. Accept a matched elevation comparison only with published ground elevations, known vertical reference and measured points on relevant terrain. Coordinates alone establish no error. Never count ground surveyed elsewhere as local support.

## Measured

Tabulate counts, proximity, class and absolute vertical difference at exact matched checkpoints. Compare to the coarser 3DEP control where supported. Check horizontal sensitivity over one raster pixel. No new correction unless at least three independent interior checks improve and no class gets worse.

## Results

The published check tables reproduced 5.12 cm root mean square height error at 75 nonvegetated sites and 16.18 cm at 68 vegetated sites. These are regional results.

Three sites fell in the local survey window. They form a cluster about 1.4 km from the breach. Their nearest active cell centres are about 367, 299 and 282 m away.

At 2022, 3022 and 3022_A the one-metre terrain differed from measured elevations by −1.7, +9.7 and −3.2 cm. The coarse estimates differed by +29.8, +44.8 and −27.0 cm. Moving a single fine-grid pixel changed the third comparison to values between −29.9 and +8.0 cm.

The first report exceeded the bounded range search. The lidar project report produced image warnings on broad extraction. Reading the six check-table pages directly recovered 143 unique records. The source receipt pins 64 document blocks.

## Physics

An independent elevation check helps at the measured location. One tightly grouped set outside the active model cannot establish a basin-wide bias.

## Prediction

No water prediction was evaluated. There were no qualifying interior check sites.

## Decision

Decline the proposed elevation correction. Obtain measured interior levels and surveyed sections across the levee.

## Limitations

These are survey validation points if available, independent of the fitted surface. They are distinct from protected model verification dates. The listed regional accuracy does not establish field error during the 1986 flood.

Published survey checkpoints evaluate the lidar product. They cannot validate 1986 terrain or the absolute stage of the flood.

## Reproduction

Use the separate survey and event archives described in the field guide, with the earlier event, partition and optical data beside each other. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_geometry_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:20:21.535600+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T15:41:43.648839+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-benchmarks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-benchmarks-20261230.json)
