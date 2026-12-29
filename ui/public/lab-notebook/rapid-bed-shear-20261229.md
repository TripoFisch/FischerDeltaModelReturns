# Why do all 24 steeper records disagree on shear velocity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-shear-20261229.html) · Steep streams · 2026-12-29 · completed

The original gravity and fixed-width hypothesis failed an exact test.

## Question

The recorded U/U star matches U divided by the square root of gRS, but U star itself differs by 2.2–6.0%. Is a different depth definition enough to explain the discrepancy?

## Method

Retain the original values. On rows 444–467 infer a possible rectangular depth from the square of reported U star divided by g times the reported slope. Test whether the reported R follows the rectangular hydraulic radius at the 1.5 m width in Table 2, and independently recover implied widths from R and inferred depth. Contrast radius-only and depth-only interpretations. Test conditions against the available ranges and compare with the remaining 59 cases with direct slope. Do not assume a source identifier or use a target velocity to set width.

## Measured

Require unrounded width agreement to one part per million before interpreting this as a consistent geometric explanation. Never substitute the inferred depth as independent geometry in a held velocity comparison.

## Results

All 24 steeper records give a dimensionless velocity consistent with reported radius and slope. Their separate shear-speed column differs from a calculation at that radius.

Using 9.81 m/s² and depth inferred from shear speed gave apparent widths from 1.5124 to 1.5337 m. Zero rows agreed with 1.5 m within the stated tolerance.

## Physics

A different depth definition might explain the mismatch, but 9.81 and the nominal width did not recover it.

## Prediction

This is a column consistency test. It does not measure model performance.

## Decision

Keep original fields and reject this exact convention. Test alternative constants separately.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-shear-20261229.json)
