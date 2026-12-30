# Can earlier bypass floods supply a missing intermediate regime?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-legacy-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Older images added actual moderate-flow views to the training comparison without substituting daily mean flow for overpass conditions.

## Question

Are enough of the already opened Landsat 5 and 7 scenes paired with instantaneous stage and discharge at the older CDEC station?

## Method

Use only the YBY station and previously archived optical records within January through May 1998, 2006 and 2011 under the existing lift and drainage development studies. The original 2015 through 2023 deployment comparison remains a separate protocol. No new satellite retrieval, no other station and no changes to the 2020–2022 optical restriction. Check scene time and frame alignment. The state station reports a March 1997 start. Request simultaneous stage and computed flow in the one local day of each existing scene, only when the existing visibility is at least 65 percent on the registered 66 by 100 window. No re-fetch of missing federal history. Compare against the earlier daily mean where already available but never substitute it as an overpass value.

Use the same event bracket, fixed and seasonal clock rules. Keep the source survey year and geometry uncertainty explicit. Report exact counts of valid and missing pixels for QA and green versus shortwave infrared. Retain the sensor-specific cloud and saturation screening from the earlier optical work. Keep duplicate interpreters of one image connected, and retain observation date as the unit of evidence.

## Measured

Report number of qualified historical dates and the number between 50 and 500 cubic metres per second. Require at least eight time-matched dates across more than one season to add an independent earlier-period control. Treat unsupported cases as missing.

## Results

Of 22 earlier Landsat 5 and 7 views, 19 had both station observations at the image time. Four were moderate.

The request guard stopped at 31 May 2006 before a following-midnight request could exceed the study month. That date was omitted. Two May 2011 dates lacked usable brackets.

On 13 April 2006, for example, the instantaneous state estimate was approximately 1,671 cubic metres per second and the federal daily value approximately 2,070.

## Physics

A daily average can span a rapidly changing wetting front. Contemporaneous brackets matter even in a retrospective test.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Include the 19 supported dates only in historical development. Preserve daily means as context.

## Limitations

The images have been studied previously on other questions. Historical gauge zero, instrumentation, road changes and daily versus instantaneous flow remain uncertain. These old windows cannot change the locked-sample definition.

Changes in geometry, vegetation, rating and spectral support separate these early winters from the recent sample.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:33:10.858399+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-legacy-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-legacy-20261230.json)
