# Can field heights test the bank solver at a second floodplain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-woodland-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Woodland has simultaneous station heights and image times across three open winters.

## Question

Do public records place the Woodland gauge on a usable elevation datum, and do any open development floods have both measured stage and independently observed inundation?

## Method

Use USGS 11453000, the setting of earlier open Woodland field surveys. Restrict water records and scenes to January through May of 2017, 2019 and 2023 inside the explicitly open 2015 through 2023 development years. Exclude all reserved dates, Jones Tract and any other site. Keep each observation on its own stated datum. Retrieve only bounded public station metadata, approved discharge and water-level readings and intersecting Landsat 8 or 9 scene metadata from the existing paths.

Prefer approved instantaneous gauge height near overpass. Require the nearest time within 30 minutes and a second bracketing value within 30 minutes. If unavailable, report daily or field records separately. Keep rating-derived discharge and field stage separate. Compare any simultaneous field visit levels and verify the active datum, temporal support, survey provenance and terrain coverage. A station altitude without a named gage datum is insufficient.

Use the same footprint as the previous Woodland field study. Inventory the available images before choosing coverage rules. No outcome labels can enter datum determination. If the absolute datum cannot be established, restrict the test to relative stage or full uncertainty bounds with a training period that excludes the tested winter.

## Measured

Report timing, missing records, paired field differences, eligible scenes, units, official source links and limitations. Require at least two different winters with usable stage and an independent image source for a meaningful stage-placement comparison. A later entry will freeze exact comparisons before scoring any images.

## Results

All 38 Landsat opportunities and 14 survey visits had approved instantaneous water levels within the required half-hour brackets. Field heights differed by 7.8 mm on average in absolute terms, with 45.7 mm at worst.

The archive supplied station-relative values in feet. None of the paired field measurements identified an absolute zero. Continuous discharge may inherit the station rating.

## Physics

Relative stage is measurable enough for an experiment. The 14 comparison heights are a consistency check on time and units.

## Prediction

The water level is supplied at the time of the image. This cannot measure forecast skill.

## Decision

Proceed to a second geography with a separate station reference test.

## Limitations

The geography and recent winter images differ from New Hope. Woodland was studied earlier using other optical dates and section data. These comparisons are retrospective. No new forecast, holdout release, hydraulic setting or assumed culvert.

The instruments and agency reporting paths can overlap. Only January through May 2017, 2019 and 2023 are in this stage register.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:43:02.342011+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-woodland-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-woodland-20261230.json)
