# Can a real compound-channel flume provide a direct comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-catalogue-20261229.html) · Physical flume · 2026-12-29 · completed

The Wallingford archive supplies measured depths and discharges. The French source was offline.

## Question

Can the physical floodplain measurements be tied to their inlet conditions and geometry?

## Method

Prioritize the French compound-channel measurements by Proust and Nikora at https://doi.org/10.57745/HJKRYH. Inspect the data catalogue, the companion laboratory paper and the license. Retain only small public measurement files and public source receipts. If this dataset is unusable, record the failure and check an alternate physical floodplain flume, starting with Wallingford FCF.

## Measured

Require observed flow depth or discharge and geometry with an interpretable hydraulic condition. Preserve the distinction between measured and computed quantities. No numerical-only benchmark, no hidden calibration and no undisclosed recovery from plotted output.

## Results

The French metadata endpoint returned maintenance status 503 twice. There is no French measurement or license claim in this comparison.

The Glasgow archive preserved the original 13,683,270-byte Wark thesis with the straight Wallingford, Northern Ireland and Newcastle experiments. Row checks use the tables directly.

## Physics

Measured steady flows at surveyed sections can test hydraulic geometry. No plotted numerical curve replaces a measurement.

## Prediction

This is source qualification only.

## Decision

Use the Glasgow source under its documented limits and keep the French experiment separate.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-catalogue-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-catalogue-20261229.json)
