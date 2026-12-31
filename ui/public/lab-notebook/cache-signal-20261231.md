# Can a dry downstream gauge tell us when an incoming wave will matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-signal-20261231.html) · Forecast scoring · 2026-12-31 · completed

Yolo had a full day of zero discharge in the available records at 122 of 137 launches. Waiting for a pulse to exceed recent dry-flow conditions cut first-day error to 10.32 m³/s with one store. Holding still beat that calculation on nine daily starts.

## Question

Can a flow threshold and measured recent agreement earn the right to change the issued forecast at Yolo and other river gauges?

## Method

We estimated the greatest routed upstream flow that previously left the downstream gauge dry. One rule kept a continuing loss. Another waited for the next predicted exceedance, then resumed the earlier handover. We also tried weighting by recent agreement in six-hour changes, a bounded response slope and an anchor at the latest measured discharge.

Every preceding forecast and all 4,140 earlier score rows reproduced before we retained 4,416 additional comparisons. Two synthetic checks covered opposite changes, zero input, dry thresholds and a later pulse. Each new calculation used only the same historical inputs and the numerical track from its own release.

## Measured

Dry and responding launches, exact 24-hour target coverage, discharge RMSE and MAE in m³/s, individual wins, losses and ties and the original timing and long-horizon sensitivity checks.

## Results

For 645 matched first-day readings the one-store threshold followed by handover scored 10.32 m³/s against 10.35 for the earlier handover, 12.69 for issued and 21.29 for strict holding. It beat issued on 22 of 27 starts. Against holding it won three, tied 15 and lost nine. Keeping a continuing loss gave 10.40. A two-store threshold gave 11.36.

Recent change agreement was positive at only 15 of 137 launches at Yolo and 43 at Star Bend using one store. Allowing it to limit the handover brought Colusa from 65.58 to 34.72, still above issued at 28.24. The measured response slope reduced Wilkins Slough from 16.65 to 16.40 but Yolo reached just 12.22 and Colusa 59.30.

In the last seven daily starts the one-store threshold gave 20.38 against 25.09 for issued. At all 133 adequately observed first days including repeat launches it scored 14.73 against 15.87 for issued.

## Physics

A dry lower reach can absorb small changes measured upstream. The preceding dry-flow envelope offers a conservative clue, though one small exceedance can reopen the estimate prematurely. A recent local match in changes also fails to establish a stable transfer through a large flood.

## Prediction

The size of this gain varied with launch selection. Most comparisons with holding were losses or ties. The improvements are insufficient for a general transfer rule.

## Decision

Reject a standalone dry threshold and a universal recent-agreement adjustment. Test whether independently available earlier forecast errors can guide the next choice.

## Limitations

Only Yolo among these six outlets recorded a full dry day at these launches. There is no independent test on a second dry channel. This reuses a short, previously examined archive.

## Reproduction

Run the signal commands in cache_forecast_20261231/README.md. Combine additional.csv with the original table. The comparison receipt verifies the original rows.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a standalone dry threshold and a universal recent-agreement adjustment. Test whether independently available earlier forecast errors can guide the next choice.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-signal-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-signal-20261231.json)
