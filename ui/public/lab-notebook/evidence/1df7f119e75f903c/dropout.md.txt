# What happens when a neighboring thermometer stops reporting?

Registered 2026-12-30T15:26:58.211229+00:00.

Does the arithmetic shared-weather forecast lose its benefit when one or more peer locations become unavailable?

An instrument can disappear or give a poor reading without changing water transport elsewhere. Omit its point information when estimating peer change, leaving the forecast at the local instrument and the independently computed channels fixed.

This is a full enumerated network-deletion test of the [arithmetic alternative](attribution.md), newly designated primary for practical simplicity. Keep the three eligible other stations threshold. Withhold one, two or three station labels in all combinations, excluding their readings and trajectories only from the shared future changes at surviving gauges. Score only locations not removed. Demand a paired local point and held-reading baseline on those same locations. Use fallback to the earlier local point method whenever fewer than three donors remain. These are measurement-point omissions. The original channel warm-up and its early station assimilation remain unchanged.

Recalculate equal-weighted station and start errors, absolute errors, 24-hour changes and lead bands separately on each supported subset. Apply the original shared gates to the intact case. In every single deletion additionally require improvement over the paired earlier point forecast and holding on all leads combined and in week two, retention of the aggregate benefit after each single-date omission, and no 24-hour-change loss. Report the distribution and worst case for larger outages without selecting subsets. Include comparisons with source-weighted half pooling and entirely suppressing borrowing whenever a single site is unavailable. Verify a synthetic missing peer never alters a retained station through the new weighting. Separately stress removal of each peer for the forecast at all six starting thermometers without removing the held-out site from scoring, as a test of the information added by that site elsewhere.

See [shared controls and decision criteria](design.md).
