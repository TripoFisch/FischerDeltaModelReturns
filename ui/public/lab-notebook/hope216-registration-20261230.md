# Can the flood stage be anchored without fitting the shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-registration-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A named vertical reference on a site page is insufficient for reconstructing a historical station zero.

## Question

What does the official site metadata mean by elevation at this particular gauge, and can historical zero height be tied to NAVD88?

## Method

Use public USGS monitoring-location definitions or a station-specific instrument description. Read static definitions and historical gauge descriptions only. Do not open recent water summaries or use any withheld year. Parse units, whether a gage datum is specified, survey method, station relocation, year and heights.

If a named gage datum for the test period cannot be verified, mark the absolute comparison conditional. Keep measured station-relative heights. Test a constant station-to-ground offset using other winters only, clearly labeled as a learned reference and not as an observed datum. Never fit to any held-out target winter. Record formal spatial and vertical uncertainty where stated.

## Measured

A claim of verified datum needs explicit location, vertical units, reference height, named datum and date support. An ambiguous station altitude alone does not qualify. Check whether paired field readings carry a specific datum or only station relative heights.

## Results

The monitor reports altitude minus 1.46 with accuracy 0.26 and NAVD88. The field records have no vertical datum. Seven historical or legacy metadata probes gave six HTTP 403 responses and one 404.

A conditional conversion assuming feet produces minus 0.445 m. A separate state reference test gave minus 0.470 m. A learned single offset using the two other winters ranged from minus 1.293 to minus 0.822 m.

## Physics

The fitted offsets vary far more than the difference between two published reference interpretations. They absorb other processes.

## Prediction

The winter excluded from each fit supplied only the test labels. Two folds use later winters and cannot represent issued forecasts.

## Decision

Retain the conditional comparison and reject a learned datum correction.

## Limitations

Do not treat a change of vertical datum as subsidence. No protected information or new forecast issue.

The failed requests do not prove the absence of a historical station record.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:45:15.967083+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-registration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-registration-20261230.json)
