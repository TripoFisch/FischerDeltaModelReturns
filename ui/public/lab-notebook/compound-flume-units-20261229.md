# Which UK flood-channel measurements and units are trustworthy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-units-20261229.html) · Physical flume · 2026-12-29 · completed

The example key swaps the depth and discharge fields.

## Question

Does the appendix header describe the supplied numeric columns?

## Method

Audit the Wark 1993 SERC FCF Phase A tables against experiment counts, bankfull limits, the largest depths, reported discharges, an independent hydraulic source and the printed cross-sections. Record any source contradiction before scoring. Preserve the ambiguity in the original slope and the flagged Series 1 and 5 records. Do not use a numeric simulation as a measurement.

## Measured

Require a traceable measured source, consistent units and reproducible row selection. Omit uncertain cases from primary tests. Retain a separate sensitivity where the source allows it.

## Results

Of 199 primary Wallingford observations, 122 would exceed 0.315 m under the wrong order. An independent study identifies the A2 depth and discharge in the opposite order.

The parser verifies the numeric ranges, row counts and source warnings. The A1 flagged reading stays outside the measured set. A5 and A7B are diagnostic. A13 remains an in-channel check.

## Physics

The measured sections, independent units and printed limits agree under the adopted interpretation. A1 outer walls still require a sensitivity.

## Prediction

No forecast is being scored.

## Decision

Keep the measurement reader and the explicit geometry alternatives in research.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-units-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-units-20261229.json)
