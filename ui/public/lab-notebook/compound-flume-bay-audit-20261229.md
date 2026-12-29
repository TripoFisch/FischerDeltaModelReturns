# Can the rectangular-section fit failure happen in the Bay river network?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-bay-audit-20261229.html) · Physical flume · 2026-12-29 · completed

The archived Bay material cannot establish how often the fit exception occurs.

## Question

Which available Bay gauge measurements have constant targets, acquire a hinged fit or raise an exception?

## Method

Inspect every SF Bay–Delta river gauge configured for the production channel-fit path. Trace genuine archived geometry inputs already available in the local project. Exclude 2025 and protected validation windows, no new external calls and no access to a live runner. Compare the unchanged fit against the guarded fit on each eligible measurement set with current lookback where supported, then on historical subsets as diagnostics. Supplement measured inputs with transparent synthetic constant-width controls. Distinguish current configuration, actual archived measurements, unsupported paths and risk-only constructions.

## Measured

Trace known exceptions, nonfinite results, repeatability and any changed fitted geometry or speed. Missing gauge support is unknown, never a pass. No production change based solely on a laboratory observation.

## Results

Across 15 routes and 46 gauge entries, one used another method, three had no direct survey site and 39 lacked full archived sections in the checked material.

The three remaining sites had nine, six and six usable observations. Only the nine-point fit ran. It returned an unchanged single curve. Older area and flow pairs cannot test width.

## Physics

A configuration entry alone cannot tell us whether a measured width is constant or whether the hinge is selected.

## Prediction

There is one directly tested Bay fit and no basis for a network-wide all-clear.

## Decision

Obtain a bounded public archive of complete historical cross-section visits in a separate study. Do not substitute synthetic widths for field measurements.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-bay-audit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-bay-audit-20261229.json)
