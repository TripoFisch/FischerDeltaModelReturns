# Can an older published station history recover missing Delta comparisons?

Register before examining recovered scores. The recent [sensor transfer test](../bay_buoyant_exchange_20261231/DELTA.md) had just 13 eligible CDEC channels on the current observation store's receipt clock. A later data refresh can replace the retrieval timestamp. Look for evidence of earlier availability in numerical forecast receipts. The earlier [thermal study](../bay_thermal_receipts_20261231/plan.md) used a previously published snapshot. The [Delta vintage study](../salt_vintage_20261231/plan.md) combined recorded observations from multiple captures. The [local memory study](../delta_memory_20261231/plan.md) combined a tide calculation with the issued trajectory. Here isolate the unchanged seven-day bounded predictor from any hydraulic trend, and ask when the entire earlier history had actually been published.

## Fixed clocks and a distinct question

The recent sensor transfer test used 42 starts between 12 November and 2 December 2026. The first published Delta EC history in this ledger appears later, on 4 December. Do not backdate the resulting gains to the earlier test. Use all matching publications with at least fourteen days elapsed by 00:00 UTC on 31 December. The preflight found 68 publications per primary variant with enough time. No extra forecasts go into the live service and no change is made to independent future issues.

Use actual publication timestamps and only the matching Delta Sturgeon and DSM2 comparison branches. Require identical nominal issues, publication seconds, Delta source issue and forcing identifier, version labels, release identifiers, point and target times. Reject contradictory publication tokens. Show whether both tokens are present. Retain all exclusions. Matching the stored forcing identifier cannot establish the original vintage of every input to the two solvers.

## Evidence for inputs

For each EC station test four sources independently.

1. A frozen copy of the current measurement store using only values both measured and fetched before the nominal issue. Use the earlier of start and receipt as a hard boundary. Never use a later-obtained value in the fit.
2. The most recent earlier Sturgeon station history with its full capture, cycle and actual publication before the nominal issue. This is the primary predictor. Verify the schema, units, station identity, monotonic timestamps, item count, encoded history digest and receipt bounds. Discard observation records received before their measurement time. Retain no row from the new issue.
3. The union of the first two, selecting the latest eligible receipt at any repeated timestamp. Exclude conflicting values at an identical latest receipt.
4. The same issue's captured history, only up to the nominal observation time but as obtained by actual publication. This is an as-published sensitivity and must be reported separately.

Use the original 70% seven-day coverage and six-hour recency gates. Expect hourly or 15-minute readings. Infer cadence from the most common consecutive time difference in each available history. Use exact times including an hourly observation timestamp at a different minute from the cycle. Require at least 70% eligible observations over 25 hours for the latest residual estimate, otherwise fall back to the previous weekly equivalent. Count site, issue and common support. Include stations with no recovered history. Never infer that a sensor with no ledger record was offline.

## Methods and comparison

Fit only the same four astronomical constituents and constant using the seven-day history. Test holding, weekly mean, the original tide fit, the additive recentered estimate, and the [weighted bounded estimate](../bay_buoyant_exchange_20261231/BOUNDS.md). Also assess the last-residual ratio and the recentered bounded ratio without reselecting coefficients from the outcomes. Keep the filed Sturgeon, DSM2, holding and fitted tidal baselines as supplied. Report any missing filed baseline separately. Freeze candidate vectors and their checksums before loading targets. The prior-only builder cannot open the observation store.

Pair a prediction only with a reading strictly after actual publication. Match the nearest measured timestamp within the repository tolerance, using the earlier reading in a tie. Exclude measurements fetched before measurement or later than the audit cutoff. Count the actual time differences and recheck with exact timestamps alone. Allow no repeated verification reading within one issue and point. Require 70% of the issued targets plus half of each day's offered targets and at least one in each of 14 days before counting the station issue. Report how far the archived targets actually reach. Never imply there is a forecast at hour 336 if the issue ends sooner.

Compare methods at identical targets. For the primary score select each measured timestamp once per site, using the earliest eligible publication covering it. Report per-site vector of scalar root mean square errors in µS/cm, median paired changes and count of wins. Also examine the first issue, all common issue-target pairs, 14th day and exact-only subsets. Suppress a site's numeric score where fewer than 24 matched readings remain. Divide unique verification dates into three separate calendar blocks ending 12, 21 and 30 December UTC, without fitting on those outcomes. The same issue can appear in adjacent blocks. This is a time-based consistency check rather than independent cross-validation on three forecast histories. No automatic promotion.

A velocity study requires speed and direction at the current meter. Count available velocity fields independently of discharge and conductivity. No scalar reading can replace those observations.
