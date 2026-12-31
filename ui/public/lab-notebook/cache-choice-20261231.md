# Can previous issued errors tell us when to follow the upstream pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-choice-20261231.html) · Forecast scoring · 2026-12-31 · completed

A forecast change routed after a clear upstream rise brought Yolo first-day error down from 12.69 to 9.79 m³/s. It beat the published forecast on 25 of 27 days. Against the last observation it won three times, tied 21 and lost three. Results at the other rivers remained mixed.

## Question

Can a recent record of forecast errors select a useful routing method without missing the first rise after a long dry period?

## Method

For each launch we matched older forecast trajectories only with downstream observations acquired by that nominal start. For a repeated target we used the latest admissible earlier publication. We checked the original station captures, excluded later revisions and required six prior measured times. Each of the six reaches lacked this support at two of 137 starts.

The primary alternative weighted each earlier approach inversely to its recent squared error. A second followed the best previous forecast. Others allowed a pulse through a dry reach when water already on the way exceeded the recent range, including a conservative check against earlier flow variability. In one case we then used the upstream issued change routed through a single store. All changes stop after the first 24 hours. Recalculation verified all 8,556 earlier score rows. Three tests covered acquisition, exact matching, overlapping releases and pulse timing.

## Measured

Verified prior observations, launches without sufficient history, wave overrides, forecast RMSE and MAE in m³/s, full-day coverage, wins and ties per start, and unchanged later-lead control targets.

## Results

For 645 first-day Yolo targets, pooling scored 11.48 m³/s root mean squared error, the recent winner 12.37 and the conservative rise with handover 9.93. The upstream-change variant scored 9.79 against 12.69 for issued and 21.29 for holding. Its mean absolute error was 1.83 against 3.13 and 4.19. All 14 quiet early days tied holding exactly. In the later 13 starts the same estimate scored 14.14 against 18.34 for issued. It beat issued on the final seven starts, 19.35 against 25.09.

For the 133 first days at all launch times meeting coverage, the same variant scored 11.45 against 15.87 for issued. Using the prior winner on wet days and the conservative handover at dry starts gave 9.21 but scored 10.95 in the daily comparison. Neither method improved day 14, which remained exactly as issued.

The pooled wet rule helped Crows Landing against issued, 0.97 against 1.28, but trailed holding at 0.72. Verona improved slightly in squared error while absolute error rose. At Colusa error rose from 28.24 to 36.62. Star Bend and Wilkins Slough also regressed in squared error. The cross-reach gate failed.

## Physics

Pre-issue evidence of a large pulse can prevent earlier dry conditions from dominating a flood forecast. Weighting by yesterday’s performance on wet reaches can be unreliable when tributaries or hydraulic controls change.

## Prediction

The largest gain depends on one sequence of wetting after many dry days. It is an encouraging local replay, with no proof that it transfers to new floods or to a second dry reach.

## Decision

Keep the one-store upstream-change alternative and the two-store handover for a future sealed comparison only. Do not apply the wet-reach weighting generally or change operational output.

## Limitations

This is a third pass through the same December archive. Error rates count paired measurements and share target times between launches. New candidates were not publicly issued. No claims about a competing forecast can be made from this comparison.

## Reproduction

Use the final selection commands in cache_forecast_20261231/README.md. Add the extra table to the previous two sets of rows and check the matching hashes.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the one-store upstream-change alternative and the two-store handover for a future sealed comparison only. Do not apply the wet-reach weighting generally or change operational output.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-choice-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-choice-20261231.json)
