# Does Sugar Cut inherit the tide too early or reverse flow too early inside the branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-sugar-phase-20261231.html) · South Delta tidal timing · 2026-12-31 · completed

The late-autumn tide itself reached Sugar Cut too early in both models. A substantial part of that lead was already present in Old River. The registered tests do not support blaming just a branch gate.

## Question

Do the November current errors follow an upstream clock error, a local water-level response or reversal relative to local stage?

## Method

Use the same six retrospective periods and both validated HYDRO packages. Rebuild Sturgeon using the original archived study code and compiled solver, preserving native operating rules and all forcings. Require byte-identical canonical digests of underlying water arrays for each start before treating the recovered stage as the original solution. Never alter the archived water to reconcile a different build.

Register Sugar Cut (SGA, 183), Old River upstream of Doughty Cut (ORX, 60), Old River near Tracy (OLD, 71), Doughty Cut (DGL, 205), Grant Line east (GLE, 206) and Tom Paine pump (TPP, 185). Use the same mapped fractions on the two solutions. Interpolate both instantaneous level profiles at the registered locations. Verify DSM2 endpoint heights from channel depth and bed. Compare interpolation between just the two channel endpoints separately. Preserve the same flow operator as the previous study and a supplementary check on instantaneous flow. Save all stage estimates before any fresh gauge retrieval.

Use CDEC event sensor 1 in feet on NAVD88 with the same fixed standard JSON and Pacific civil CSV cross-check, exclusions and 80% hourly support as the Sugar Cut study. Reuse the previous SGA records. Use independent official time labels at the five other sites. Keep raw stage and stage with individual period means removed separate. Match every head-to-head comparison to the same accepted gauge points. Preserve the previous fixed baseline with up to six hours of history.

Fit the observed, Sturgeon and DSM2 signals on identical valid records to an intercept, linear trend and sine and cosine at M2, S2, K1 and O1 frequencies. These are diagnostic fits to each separate time series. No fitted phase or amplitude can be passed into a forecast. Require full rank, condition number below 20 after centering and scaling the trend, M2 stage amplitude at least 0.1 ft or M2 discharge amplitude at least 10 cubic feet per second in each series. Use wrapped model peak minus measured peak in minutes. Repeat with only M2, intercept and trend, and at hourly instants. Retain a comparison with the quality-reviewed flow series on its own supported dates.

On the two designated November starts, require the SGA flow lead relative to SGA stage to exceed 30 minutes and the magnitude of both Old River stage errors to be below 15 minutes before singling out local momentum or branch timing. Use common valid timestamps across flow and stages. Require the control and alternate clock and harmonic checks to agree on direction. Otherwise retain competing causes. Report directional shortfalls at the other periods without changing a gate or a timestamp.

## Measured

Paired stage errors and datum checks, native hydraulic digest identity, harmonic timing of level, discharge and their difference, direction support, alternative sample clocks.

## Results

All six hydraulic reproductions matched the previous canonical flow, volume, pool, boundary and flooded-area digests. The largest difference between DSM2 depth plus bed and its independent endpoint water surface was below 0.000001 ft. Sixty fresh gauge responses supplement Sugar Cut’s existing paired records.

Across 47,891 measured water levels at six gauges in six periods, mean raw stage error was 0.59215 ft in Sturgeon, 0.59183 in DSM2 and 0.95216 for holding the last reading. Removing each mean stage gave 0.35504 ft, 0.35491 and 0.58891 respectively. All 36 direct pairs tied within 5% for either water-level measure. Sturgeon beat persistence on 29 raw and 31 mean-removed pairs.

On common November 2 observations Sturgeon’s main twice-daily wave arrived 45.7 and 19.4 minutes early at the Old River controls, 42.6 minutes early at Sugar Cut and 74.9 minutes early in the local flow signal. On November 19 the corresponding leads were 68.3, 45.2, 66.1 and 82.4 minutes.

The extra flow lead relative to the local stage was 32.3 minutes and 16.4 minutes. Hourly samples gave 32.8 and 17.0 minutes. The single-frequency fit gave 30.8 and 12.9. The separate quality-reviewed November 2 flow gave 28.3. Neither start cleared the control timing gate. Both summer flow comparisons were too incomplete for that test.

The larger raw error near the Tom Paine pump averaged 1.34 ft in each model. Its local M2 amplitude was too weak for the registered phase comparison. Treat the pump water-level bias separately from the common tide.

## Physics

Although the two solvers initialize on different dates, the paired water levels and flow errors are nearly identical. At Sugar Cut, discharge leads the local tidal error by another 16 to 32 minutes. Nearby stage timing also drifts, so a single local correction is unlikely to address both errors.

## Prediction

If the November error is mainly a late response of the actual branch, modeled Sugar Cut flows should lead the observed twice-daily tide by over 30 minutes beyond the local stage error in both starts, with smaller errors in two bracketing Old River stage series. An issue shared across the wider Delta could move all three water levels together.

## Decision

Retain the current solver, timestamps and gate assumptions. Check how the lead develops along Old River and the wider Delta. Recover the independently measured dates and states of temporary barriers before trying a local change.

## Limitations

The November dates were selected because of the flow result. The six starts reuse historical archive data with conditional observed boundaries. Short-window harmonic estimates describe these particular records. Estimated spring-neap and partial fortnight signals can mix. A phase diagnostic is not direct evidence of pump operation.

## Reproduction

Use isolated fresh output folders on the private Bay server. Keep all historic inputs and prior seals read-only. Preserve solver and field hashes.

## Record history

- 2026-12-31 · Registered two November tests and public six-start replication rules before recovering signed phase or original Sturgeon water levels.
- 2026-12-31 · Rebuilt the six deterministic histories and preserved their identities, then captured five sites in two formats. The same-second collection guard deferred acquisition until the seal was older. The paired stage and phase scores reproduced exactly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-sugar-phase-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-sugar-phase-20261231.json)
