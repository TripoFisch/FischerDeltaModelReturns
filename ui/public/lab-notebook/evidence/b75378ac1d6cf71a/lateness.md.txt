# Do the gains survive delayed thermometer readings?

Registered 2026-12-30T15:27:49.448963+00:00.

Can the local and pooled point forecasts still improve when every verification instrument is fifteen to sixty minutes late at launch?

A networked point estimate must be recomputed from records already observable at issue. The channel forecast has no recent input from these thermometer sites. The previous assimilation at hour minus 143 precedes all delays here.

This study follows the [outage test](dropout.md). Reconstruct the earlier point algorithm using fixed archived channel forecasts, passive survival and sensitivity tags, the previous measured-point equivalent depth and transported sunlight terms, archived meteorology and only earlier water readings. No stored earlier projection weighting or temperature change may be reused. Recompute the empirical slope and energy balance, prior offset, current held temperature, 25-hour cycles, surface energy at the earlier measured state and delayed smoothing. Reproduce the existing undelayed point estimates to 0.00001°C before accepting tests.

Set a simultaneous deterministic water-observation delay of fifteen, thirty or sixty minutes on all sites by removing the latest observations at issue. Do not shift the observation clock. Keep the historical start time fixed. Keep earlier water, atmosphere, boundary and startup calculations frozen. This tests the new point estimator, not a stale weather or driver feed. Recalculate peer eligibility and estimates without any later observations. Pair every delay against its own latest observed temperature at or before that cutoff and the corresponding rebuilt unshared point estimate. Include the original forecast as an additional comparison. The primary estimate is arithmetic sharing under a one-hour delay. Earlier one-hour hold, 25-hour coverage of at least 80 values and day-count criteria from prior studies still apply. Mark any loss of support. When the point estimator cannot run, retain the underlying channel forecast. Where no held reading is available, report the dropped site separately.

Apply the original evidence gates to matched stale controls separately for each delay. Use the undelayed controls as a reference only. Inject a synthetic disturbance in the withheld interval to verify that the recomputed forecasts never change. A later publication time is not inferred from a fixed delay. These runs cannot substitute for real prospective evidence.

See [shared controls and decision criteria](design.md).
