# Can the missing clock hours be recovered without inventing flows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-recovery-20261229.html) · Tributary routing · 2026-12-29 · completed

Earlier reported daily readings restored all six launches without filling any target observations.

## Question

The new CDEC hourly sample has incomplete histories for four of six supplemental issues. Can subhourly station records recover the missing coverage while preserving the original no-fill score?

## Method

This support follow-up was registered after inspecting gap dates but before inspecting transfer accuracy. Follow the original gauge plan. Fetch targeted CDEC sensor 20 event observations for the missing November, December and January dates at the eight non-weir gauges. Fill only absent hourly samples with exact on-hour readings. For incomplete history use prior daily sensor 41 as an explicitly secondary sensitivity. Never use daily estimates to create target readings. Report the original complete-case comparison unchanged, plus the two fallbacks with exact support counts and timing. Keep missing spill data unknown.

## Measured

Use the sealed model and scoring code without changes. Require that accepted launch times, forecast windows and 18-hour target rules are preserved and that later observations do not change predictions. Neither rescue variant can erase an originally failed criterion or justify promotion.

## Results

Exact event-hour matches raised support from 84 to 123 matched gauge days. Replacing 27 missing history slots with earlier daily means yielded 243 of 252 mainstem pairs and 120 of 126 with weather. All 4,926 originally finite forecast and interval values remained unchanged for each alternative.

Across the 243 pairs holding scored 271.33 m³/s, the provider mean 129.95 and winter routing 143.46. Across the 120 weather pairs the corresponding hold and provider values were 328.51 and 134.10. Independent forecasts scored 240.37 and agreement-based adjustment 141.67.

## Physics

Limited recovery improves support while preserving observed targets. Historical timestamps cannot establish live arrival of the earlier daily reports.

## Prediction

The broader replay leaves the provider ahead. Keep the strict primary comparison visible.

## Decision

Use the expanded support for sensitivity studies only. Check publication delays before considering any live recovery.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-recovery-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-recovery-20261229.json)
