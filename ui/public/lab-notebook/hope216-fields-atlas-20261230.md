# Can California field inventories independently identify the wet boundary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-atlas-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Public maps identify field divisions and candidate waterways, with no dated gate states for the selected site.

## Question

Which official irrigated land, field, channel, levee and outlet layers actually cover the target, and how current are they?

## Method

Use anonymous official data and public agency metadata only, with bounded requests and no account, signed archive, rate-limit retry or protected outcomes. Look for pre-February 2023 crop or physical field boundaries on the California water agency or state land repositories. Include recent revisions only as clearly labeled retrospective checks. Seek an independent water network or hydraulic structure description that might explain a division in the floodway.

Filter candidates by the registered study footprint, source, year and available metadata independently of location fit. Read only public feature geometry and scientific categories, omitting ownership and incidental attributes. Preserve official URLs, coordinate systems and digests for all selected sources and record unavailable services.

## Measured

Report the number and vintage of useful mapped layers, scale limitations, key failures and whether their data include hydraulic states or dated discharge. Record which evidence dates predate the target.

## Results

The state inventory listed 33 crop resources. The 2020 to 2023 polygon services worked. Our requests for earlier 2016, 2018 and 2019 services did not resolve their metadata.

The four service items were created in March 2023, April 2024, March 2025 and April 2026. Even the earlier crop years are retrospective evidence for the February 2023 event.

The earlier emergency-services mapping included 27 local waterway records, 28 levee records and two gates. We found no pump or weir record in that selection.

## Physics

The field and channel sources have different definitions and survey dates. A map feature is a candidate for an independently checked connection.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Restrict the crop comparison to these four documented sources and label later revisions clearly. Carry mapped control locations as geographic evidence only.

## Limitations

A map of agricultural uses can derive from similar imagery and may have later revisions. It cannot measure gate position, a pump schedule or realized irrigation.

A missing feature or unavailable endpoint cannot establish that a controlling structure is absent.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:32:19.381891+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-atlas-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-atlas-20261230.json)
