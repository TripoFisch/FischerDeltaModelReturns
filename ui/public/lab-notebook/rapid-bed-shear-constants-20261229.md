# Could gravity rounding or a different constant width explain the shear column?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-shear-constants-20261229.html) · Steep streams · 2026-12-29 · completed

Two different conventions can explain the workbook columns without changing a reading.

## Question

The 1.5 m channel hypothesis missed its one-part-per-million test. Are a conventional gravity constant or a single alternative channel width sufficient?

## Method

Apply the same rows 444–467. Test a fixed 1.5 m width with conventional g choices 9.8, 9.80665, 9.81 and 9.806 m/s squared. In a separate alternative recover a single median width at g = 9.81 from the first twelve rows only, and check rows 13–24. A third diagnostic fits the linear identity 1/R = g S over U star squared plus 2/W on the first twelve rows. Test both coefficients on the remaining twelve. Retain every alternative. This recovers a convention only and does not forecast measured velocity.

## Measured

Keep the same relative tolerance of one part per million on implied width. A visually close trend cannot be promoted into an instrument correction. No refitting on the last twelve rows.

## Results

Using 9.8 m/s² with rectangular depth and a 1.5 m width matched 24 of 24 implied widths within one part per million. The other three gravity choices did not.

Fitting gravity and width together on the first twelve rows independently recovered 9.8 and 1.5. All remaining twelve matched. Width alone at 9.81 matched none.

## Physics

The recorded dimensionless speed uses hydraulic radius. The separate shear column is consistent with depth and a rounded gravity constant.

## Prediction

The result resolves a dimensional inconsistency. It does not identify a laboratory or prove instrument calibration.

## Decision

Preserve the raw fields and document the convention.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-shear-constants-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-shear-constants-20261229.json)
