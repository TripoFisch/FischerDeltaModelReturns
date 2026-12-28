# Does the Oroville release rule conserve inflow at the storage limit?

Registered December 27, 2026 UTC before this local test. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including station-based flow sampling at Gridley.

Does the flood-control calculation deliver the same volume to the river that it removes from reservoir storage when the capacity limit is reached between steps?

Use known storage, inflow and controlled releases. Trace the crossing through release generation and extension onto the river grid. Compare the prior step rule with a volume-limited crossing and direct application of known release changes.

Measure volume residuals, inferred cap overshoot and released flow after the join. Test an initially full pool, a partial step, a free pool, a fall in inflow, missing forecasts and an already high pool.

Freeze the river and reservoir records as of each synthetic issue, with no target observations used. Only repair a loss or creation of water reproducible on the old code and reduced to floating point precision on the new rule. Preserve the measured issue value and the minimum release rule. Do not drain initial excess in one step. Require the existing reservoir, river and publication tests. No tuning to Gridley or attribution of its low bias from flood tests. Predictive advancement requires separate matched actual events.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
