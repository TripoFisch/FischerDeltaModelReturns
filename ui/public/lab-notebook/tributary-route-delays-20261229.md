# How far does the Bend Bridge pulse travel in a day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-delays-20261229.html) · Tributary routing · 2026-12-29 · completed

The two reaches have very different travel times. The November upper transit was slower than its historical average.

## Question

Can historical clocks and the actual mapped channel length explain a later flood crest in Colusa and Wilkins Slough?

## Method

Read the gauge chainages and channel coordinates from the region's NHDPlus river map. Estimate one-to-four-day response weights and bounded speed pulses using only full historical CDEC means in 2018–22. Diagnose prior peak timing, hourly lag and flow loss on the old evaluation dates. Compare at the three river gauges. Report active weir heights and spill magnitudes separately on their supported days. Do not assume missing telemetry is zero.

## Measured

Leave any overflow record unscored below its reporting threshold. No direct inference of river speed from crest lags alone. Separate timing of a common surge and local inflow at intervening tributaries.

## Results

NHDPlus places Colusa 187 km below Bend and Wilkins 40.5 km farther. Daily 2018–22 flow-change fits assign mean delays of 33.2 and 11.5 hours.

In November 2024 the recorded crest times were 54 hours apart for the first pair and eight hours apart for the second. The mainstem peaks reached roughly 1,587, 1,284 and 740 m³/s. Nearby Colusa and Tisdale weirs reported separate maxima near 742 and 446.

## Physics

Individual peak times need not trace one parcel. Tributaries, storage and spill can change their order and magnitude. A single travel speed is unlikely to explain all events.

## Prediction

The mapped path and historical timing support predictive tests but do not prove which transfer is reliable.

## Decision

Retain separate channel and lateral-flow hypotheses and score each against all available stations.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-delays-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-delays-20261229.json)
