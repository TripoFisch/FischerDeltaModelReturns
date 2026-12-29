# Does the shape fit enforce a historical upper cutoff on its own?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-cutoff-20261229.html) · Field hydraulics · 2026-12-29 · completed

The historical shape callback can admit surveys taken after its intended origin.

## Question

The fit function accepts a clock for a ten-year lookback. Does it also guarantee that a historical replay cannot see later surveys?

## Method

Use a wholly synthetic step between pre-cutoff and post-cutoff survey geometry at a registered site. Keep the selected time fixed and compare the stock fields.fit_shapes with the same fields and a prior-only callback. Check the runner publish wrapper separately with a synthetic in-memory store and clock-neutral prefilter in the research harness. Verify shift independence after removing all later surveys. Inspect the source call path without assuming any historical archive was actually contaminated.

## Measured

Any response to a later synthetic observation proves that the tested call must be given time-filtered inputs for a historical replay. Report the distinction between a potential exposure and a verified past error. Preserve all production files.

## Results

At a fixed historical clock, adding synthetic future measurements changed estimated area at 10 cubic metres per second from 7.096 to 10.036 square metres. The shared field fit and the publication wrapper both changed by the same factor of 1.414.

Removing those later rows returned exactly the original answer. The lower history limit alone is insufficient for a historical upper cutoff.

## Physics

A genuine future section change has no place in an earlier reconstructed hydraulic state. This question concerns information availability.

## Prediction

The synthetic example confirms an exposure in the isolated call path. It says nothing about which stores or previous runs contained such visits.

## Decision

Require an explicit historical survey clock for replays and test alternate remedies in an isolated package.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-cutoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-cutoff-20261229.json)
