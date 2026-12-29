# What was measured in the Tsinghua flume and the steeper stream comparisons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-archive-20261229.html) · Steep streams · 2026-12-29 · completed

The archive supports a 175-run physical flume test and several separate conditional comparisons.

## Question

Can archived measurements be connected to specific experiments without treating the entire compilation as a single steep rapid?

## Method

Recover only DOI-listed measurement tables and metadata, bounded by 15 MB per file and 30 MB total. Verify declared license, checksums, variables, units, repeated conditions, sample identities and experimental controls. Compare with paper Tables 1 and 2. Do not mix compiled rigid vegetation with the separate parallel vegetation study. Keep measured flume data distinct from field data. Prepare only unit and identity checks before scoring.

## Measured

If the source is incomplete, retain its limitations. Reject ambiguous units and unavailable metadata instead of inventing slope, flow or roughness.

## Results

The 2024 versioned public deposit contained a single workbook with 722 numeric rows. The corresponding paper describes 176 new Tsinghua observations and mentions a larger overall compilation.

The 175 rows matching a width of 0.8 m have distinct bed measurements, area and discharge. The workbook has no named setup or obstacle field.

## Physics

A real flume test is available. It does not follow that every row is a steep rapid or that each obstacle can be identified.

## Prediction

No missing experiment was fabricated or replaced by a simulated run.

## Decision

Use measured, identifiable conditions only and carry the count discrepancy.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-archive-20261229.json)
