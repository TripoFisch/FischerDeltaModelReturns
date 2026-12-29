# Which Bay surveys actually supply the river model's channel geometry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-routing-20261229.html) · Field hydraulics · 2026-12-29 · completed

Several river reaches could not be given a direct power-law section from this historical survey window.

## Question

The region lists tributary and connection stations alongside the main river. A registered site can be appropriate for a transfer test without directly supplying a published channel shape.

## Method

Resolve each river with the runner's river_chain and fields.fit_shapes. Distinguish release and main gauges from other roles. Compare shape sources at the 2021 and 2023 training cutoffs using only earlier rows. Include the fixed-width reach, gauges borrowing another fit, channels with no direct gauge and missing support. Separate direct active-site results, broader transfer only and shared identities using the already frozen two selections. Never claim the bounded archive reproduces an actual published cycle.

## Measured

Require exact source provenance through object identity or an explicit unsupported outcome. Count a site once per score even where used on multiple reaches. Never attribute a tributary-only survey score to an operational main channel.

## Results

The current main and release path references 28 distinct power-law survey sites. The final prefix provided 23 direct active fits. The bounded callback had no source for Feather, Mokelumne, Calaveras or Merced. Putah uses its separately specified wide-channel law.

The Cosumnes station MCC borrowed 11335000 about 39.6 kilometres away. On the scored main and release subset, control area log error was 0.308 and 0.386. One-year weighting gave 0.369 and 0.363. The independent alternative gave 0.333 and 0.367.

## Physics

A site listed in a regional registry is not necessarily used to build an operating reach. A bounded missing fit does not show which older surveys are currently stored.

## Prediction

The main-channel subset confirms a loss in 2023 and gain in 2024. Tributary-only scores were not counted as a main-channel success.

## Decision

Preserve station provenance and prioritize measured profiles on unsupported reaches, particularly Feather. Do not infer a current outage from this historical subset.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-routing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-routing-20261229.json)
