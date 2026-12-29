# Does a parallel tidal path near Chadbourne change the measured salt pulse?

Registered 29 December 2026 UTC after the
[static split check](chadbourne-section-plan.md).
Do not infer forecast skill from the geometry. This study
uses repeated historical development dates from 2026.
The extra SNC and CYG records now have known errors, so they
are development observations here. Do not retrieve new dates,
alter observations, use the private holdout or enter a protected
period. The [original gate study](gate-replay-plan.md) and
[western gauge protocol](western-blind-plan.md) define the inputs,
units, sampling, masks and limits. Use their 2.1.3 local Sturgeon
solver, protected start policy and unmodified observed boundaries.
No DSM2 solution inside the new branch.

## Candidates before any replay

* Existing 477 remains the primary control. Keep a numerical
  **chtwin** made from two identical paths at the original
  frictional length, with +1 m width partition. Reconstruct
  a separate no-edit run only where needed to distinguish
  startup and instrumentation effects.
* Append the new width-partitioned branch as 90477 only between
  390 and 388, using the three fixed static tables and no new
  nodes. Keep each original water level and assign discharge
  and stored salt by width fraction. Preserve channel IDs and
  positions of all preexisting observations. Use the original
  dispersion parameter and all node withdrawals, return flows,
  control gates and station positions once each.
* **chshort** uses the static +1 m split and the measured
  58.24 m frictional distance difference. **chlow** and
  **chhigh** use the independently derived width fractions
  at +0.5 and +1.5 m. Keep both hydraulic inertia lengths
  fixed. The primary change is friction, not gravity. The
  new path is a homogenized two-ended channel, not a claim
  about represented transit time over the shared portions.
  Do not select a width from the results. Exclude the extra
  bank and unverified curvature trials.

## Numerical checks

Run October 3 and then August 19 and November 2 at 08 UTC.
Only extend an eligible change to September 3, October 18
at 08 UTC and November 19 at 12 UTC. These are 336 h, except
November 19, limited to 332 h. For each study date require
the symmetric split to clear the control tests before
admitting the mechanism on that date. At the first trial,
failure blocks other runs until diagnosed.

Verify all shares, combined initial water volume, exact
outer level series and water transfer through both arms.
Require exact split-section closure from the prior test,
unchanged initial salt mass to 1e−12 relative, finite and
nonnegative states, branch volume imbalance under one part
per million of gross flux, same inherited station order and
quarter-hour clock. Keep any divergence from the archived
water as a separate quantity from the branch ledger, including
unsteady storage caused by the advancing calculation. Check
initial water closure against equivalent undivided conditions
to one part per million. Compare daily water gain and loss,
reversals, gross flows and net flow separately. The old and
new tracer budgets must retain the earlier one part per million
residual guard. Demand symmetric control agreement with prior
results within 0.1 µS/cm peak at every comparable forecast point,
0.0001 ft peak at matched gauges, and 0.01% in net combined
flow relative to peak flow. Report whether the tighter earlier
0.00001 µS/cm replay threshold would pass. Different salt solver
segmentation or nonlinear iteration can violate equivalence.
Do not count a numerical shift as a physical improvement.

## Prediction decision

Use SNC and CYG with the earlier agency and card positions,
hourly series and quarter-hour quality checks. Run the
primary friction trial on the three pilot dates only
after equivalence checks. Require improved mean SNC error
at the primary position, no increase over 5% in either
site's mean, improved western mean and downshift in stage
or EC on at least two dates, and all numerical checks,
before testing the extreme fractions. If a pilot lacks
enough measurements, document the affected support and
withhold it. To extend, require the geographic sign at
both width alternatives. Compare each trial to both the
original and its same-date symmetric control.

For all extended trials require improvement in EC and
demeaned stage on a majority of supported western records,
at both positions, for both means and under the earlier
five-percent station limit. Retain at least four supported
starts per gauge. Report uncertainty from alternate positions
and deleting the largest residual. Use DSM2 HYDRO separately
at those stations for measured stage only. Compare against
holding the initial EC when available. Require the earlier
whole-network masks, issue-matched DSM2 QUAL, holding the last
reading, local vetoes and seven bands to pass before further
use. A failed pilot cannot be promoted and needs no extension.
Keep all failure evidence and controls in the notebook.
