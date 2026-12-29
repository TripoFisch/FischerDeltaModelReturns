# Does reported water slope give the answer away?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-gradient-20261229.html) · Steep streams · 2026-12-29 · completed

Using the experimental bed grade and using the reported slope answer different questions.

## Question

The observed slope varies from the fixed experimental grade. Can a method still work using only the independently known flume grade, width, flow and bed?

## Method

For every main Tsinghua method separate slope from the workbook and a fixed 0.005 bed grade from the paper, with 0.8 m width. Test both velocity at reported depth and predicted depth given the workbook flow. Treat measured slope as a retrospective conditional diagnostic only. Use the fixed grade as primary for independent depth, biased by any unmodelled end control or tailwater. Never train a free slope per test run.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

The nominal grade was 0.005. Reported slopes varied from about 0.00278 to 0.01341. With measured flow the fitted bed response gave 11.82 mm at nominal grade and 14.83 mm using reported slopes.

The calibrated Manning control gave 14.10 and 21.84 mm under those two assumptions.

## Physics

Water-surface and energy gradients may vary with the obstruction and discharge. A measured gradient can already encode part of the response.

## Prediction

The preferred test uses independently known bed grade. The other comparison remains conditional.

## Decision

Keep the two calculations distinct. Do not infer an operational slope from target measurements.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-gradient-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-gradient-20261229.json)
