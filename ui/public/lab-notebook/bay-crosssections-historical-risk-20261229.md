# How large could the historical survey leak be for the actual Bay field archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-historical-risk-20261229.html) · Field hydraulics · 2026-12-29 · completed

Intentionally including later fieldwork changed estimated area by over 5 percent at seven of 23 active sites.

## Question

A synthetic change does not establish that observed sections would be affected. Can the difference between pre-cutoff and full-archive reconstruction be isolated for audit without contaminating held tests?

## Method

Run only after both held scores are complete and hashed. Compare the isolated 2023 origin with 2017–22 records against the same origin supplied all 2017–24 field geometry. Compare predicted shape at fixed, earlier training-flow quartiles for directly active stations only. Keep the intentionally contaminated comparison completely separate from held scores. No access to live-runner archives or production data. Mark stations whose direct-fit support changes, especially routes left without a direct source.

## Measured

Do not report contaminated reconstructions as forecasts. Report only differences in geometry or provenance relative to the training-only reference. Never use this diagnostic to pick a method or modify a score.

## Results

The audit ran after the held scores were hashed. At the original training discharge quartiles, the median absolute change in area was 1.99 percent. At Cache Creek near Rumsey one change reached 50.84 percent. Five sites exceeded 10 percent.

The largest mean-depth change was 26.01 percent and the largest bulk-speed change 47.48 percent, both at the Tuolumne below La Grange Dam. The identity of the selected source did not change on this bounded archive.

## Physics

The risk is substantial even where the active station remains the same. A different shape changes assumed storage at the same measured discharge.

## Prediction

These are two alternative reconstructions, one intentionally contaminated. Neither is an issued forecast, and no actual deployed exposure was verified.

## Decision

Prioritize the isolated historical clock fix for review and keep the risk audit independent of model selection.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-historical-risk-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-historical-risk-20261229.json)
