# Does the Cottonwood gauge disagree with its other record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-revisions-20261229.html) · Tributary routing · 2026-12-29 · completed

Cottonwood’s two public records disagree by more than can be explained by a change in the startup sample.

## Question

An apparent 10.97 m³/s mean difference between DWR hourly averages and previously retrieved USGS Cottonwood daily means could affect starting flow. Is it confined to one storm?

## Method

Compare CWA and the other five overlapping CDEC gauges against the same USGS sites at the preceding six research issues. Cross-check DWR hourly against the DWR daily archive, compare CDEC with USGS on paired launch hours, then swap raw versus previous-day-only startup inputs without changing verification days or modelling coefficients. No private hardware health claim.

## Measured

Report full overlap and the worst discrepancy including dates and flags. Distinguish independent sensors from agency mirrors. Use a ±5% perturbation as a scenario only. Keep the supplemental dates outside this diagnostic.

## Results

Across 68 winter days the CDEC hourly averages and USGS daily means differed by 14.35 m³/s on average. On January 5 the two values were 410.67 and 356.79. CDEC's own reported daily mean was 410.57. Both series appeared unflagged on that date.

Replacing the latest CDEC startup readings with time-matched USGS values changed the three-issue winter Bend RMSE from 293.23 to 292.86 for the direct linear rule and 289.21 to 291.58 for the soil alternative. Using previous means or ±5% input changes also left large misses.

## Physics

The difference is consistent with distinct archives or rating revisions and is not evidence of broken hardware. A small launch sensitivity does not establish a small verification uncertainty.

## Prediction

The station discrepancy deserves review. It cannot rescue the missed forecast pulses by changing initialization alone.

## Decision

Keep both source histories, flags, and raw clocks. Apply no retrospective correction to gauge values.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-revisions-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-revisions-20261229.json)
