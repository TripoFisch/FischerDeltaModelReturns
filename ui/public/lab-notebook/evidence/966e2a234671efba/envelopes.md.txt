# What counts as time in the river and the basin

All river crossing durations and flow indices are confined to each original measurement period. Use the exact first state as the left edge of the first interval. Retain both nodal endpoint checks. Positive record counts omit that left edge.

The frozen envelope saved by the nonlinear basin scripts covers the full numerical stability check **including warmup**. It cannot by itself date an exceedance. Treat an envelope below the crest as evidence of no crossing anywhere in that computation. Treat a higher envelope as unknown in the verification period. Do not score any duration, assign an event to an issue, infer a within-window crest height, or combine these envelopes with the river time series. Save them in a separate support file with explicit windows.
