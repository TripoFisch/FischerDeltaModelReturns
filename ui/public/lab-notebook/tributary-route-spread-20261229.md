# Can a real hydrology component improve forecast coverage without an excessive range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-spread-20261229.html) · Tributary routing · 2026-12-29 · completed

Broader ranges caught more high flows but lost precision.

## Question

The previous spread test widened the envelope considerably. Can less conservative physical uncertainty retain coverage on a different winter?

## Method

Use a common site mask across Bend, Colusa and Wilkins. Compare native HEFS 10th–90th percentile daily intervals against their union with a physical estimate, a bounded and lead-specific widening driven by routed disagreement, and recentering at equal width. Use 80% interval score, empirical coverage and mean width by lead and site. Distinguish native weather uncertainty from hydrologic alternatives. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Require at least 80% joint empirical coverage without increased mean width or higher interval score, and no site or lead-14 interval-score regression. Do not claim reliable calibration on sparse or overlapping issues. No fitting on supplemental dates.

## Results

The supplied central 80% band covered 52.4% of 84 gauge days at an average width of 207 m³/s and interval score of 611.4. Including the local range increased coverage to 64.3%, width to 477.8 and score to 852.7. Lower scores are better.

A bounded alternative covered 71.4% with score 705.1. Keeping the width and shifting the center caught only 38.1%. Day 14 coverage rose from half to all six observations under the union.

## Physics

Disagreement carries some information but widening for every large error can overwhelm any improvement.

## Prediction

All combined approaches had a worse interval score. Six final-day readings cannot validate the apparent coverage gain.

## Decision

Reject broadening by this rule. Keep original uncertainty and report its coverage gap.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-spread-20261229.json)
