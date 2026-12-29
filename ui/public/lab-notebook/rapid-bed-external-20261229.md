# Do the flume results carry into the independent, steeper records?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-external-20261229.html) · Steep streams · 2026-12-29 · completed

Roughness-aware speed estimates transferred better than a uniform drag control on both anonymous sets.

## Question

The anonymous archived data include slopes, radius, diameter and topographic relief. Can the same formulas reproduce their velocities?

## Method

Retain rows 444–467 and 635–693 as distinct tests only when slope, radius, roughness and speed are positive. Use reported R in place of hydraulic depth, with the actual wide_channel control using R as its effective depth. Compare Cheng or Ferguson-style variable-power fits, Sturgeon Manning and the new drag models without retraining. Use no slope inferred from U star or target. Repeat as a diagnostic only for the full direct-roughness set using U star over square root of gR if slope is missing. Keep the two separate comparisons physically distinct. Check independent agreement of U divided by U star with the corresponding archive column and disclose any discrepancies.

## Measured

Require matched positive support, smaller velocity RMSE and mean absolute percentage error in both directly supported sets. Do not assign field or flume names without a source. Data that lack slope cannot count toward transfer.

## Results

On 24 records at 2–6% grade the fitted whole-bed law reduced velocity error from 0.181 to 0.120 m/s against calibrated Manning. The relative absolute error fell from 64.5% to 38.9%.

On the other 59 direct-slope records it reduced error from 1.218 to 0.227 m/s. The centerline formula did better there at 0.116 m/s. A further 167 records needed inferred slopes and are separate.

## Physics

Topographic relief can constrain resistance in rough reaches. These records supply radius and do not identify a Bay channel.

## Prediction

The matched conditional velocity test passed against Manning. It does not establish independently issued forecast skill or which formula is best everywhere.

## Decision

Retain the conditional velocity evidence only.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-external-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-external-20261229.json)
