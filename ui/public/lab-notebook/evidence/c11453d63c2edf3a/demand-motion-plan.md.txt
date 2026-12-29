# Do distributed withdrawal cutoffs survive a physical and numerical challenge?

29 December 2026 UTC, following the initial
[Tom Paine pilot](demand-switch-plan.md). On the two dry periods, allocating
a linear fraction of demand instead of an on or off command reduced the
large conductivity error on August 19 and the smaller error on October 3.
At TPP the August point water level error increased. October 3 improved.
The two dry periods have informed this question. Use the same six
2026 conditional development dates, the 300 s controls, observation
rules, storage, withdrawals, geometry, release and legal source checks.
No protected period, new observed operating history, fitted adjustment
or change to published measurements.

## Check the hypotheses already in progress

Use the exact archived controller, the two separate 2.0 and 2.2 ft
relays and both continuous laws in the previous study. Finish every
eligible six-date comparison, including the unchanged states on October 18
and November 2. Do not pretend that inactivity tests performance under
drawdown. Annual demand schedules are inputs. No sensor directly measures
these four withdrawals. Compare instantaneous demands, realized volumes,
reversals, bypassed shares and delivered conductivity on the two dry pilots.
Compare the original trigger site 151 with the 19.77 m pressure location,
and the unchanged channel 185 conductivity location with that elevation
measurement. Neither should be relocated for scoring.

Use the [same effective split](swap-switch-plan.md) with the wider carrier
exchanged on August 19. Test the original solver against its control with
the common linear fraction. Recheck that case with the
[minimum residual inlet](node-valve-plan.md), always comparing the altered
withdrawals to their own unsplit version. Include the standard cutoff
unchanged under the minimum formulation. Keep the full command and
weighted histories. Evaluate exact command equality separately from
roundoff in continuous demands and from crossing an on or off endpoint.
Record peak discrepancy and its cumulative absolute volume. Keep the first
study's exact numerical guard for claims of identity, even if an
infinitesimal difference cannot cause any engineering change. Apply all the
critical EC, stage, flow, mass, equation and operation tests. Extend to
October 3 and the local-head option if the hydraulic and regional
conditions allow. A raw-score gain does not excuse a failed pressure
or equivalence check.

## Two physical alternatives in the same existing transition interval

The historical code has full memory between the off and restart levels.
The previous continuous response has no memory. Test the same common head
with the following two limiting constitutive rules. They preserve both
cutoffs without a trial width chosen for skill.

* **Overlapping pump relays**. Equal rated shares have ranks from 0 to 1.
  A rank p shuts off below 2.0 + 0.1 p and resumes above 2.1 + 0.1 p in
  feet. Individual relays retain half the existing head deadband. The
  aggregate active fraction is the previous fraction constrained between
  the restart and shutoff distributions, both clipped to [0,1]. This is
  a rate-independent model of simultaneous but different switches.
* **Head-limited intake**. Bound the active fraction above by one,
  below by zero and in between by the square root of the normalized
  available pressure head (h minus 2.0 ft) divided by 0.2 ft. This is
  the limiting response of a submerged intake with a quadratic loss and
  an independent cap on demand. It has no hysteresis and makes no
  assertion that the actual machines run under this law.

Use only the previous accepted water level. Start from the original
command. Preserve suction sign, capacity and the same four affected
components for these comparisons. Require the same numerical budgets,
safety and complete record-by-record command checks as in the original
experiment. Retain all dry or failed states. Separate controllers from
any inference about seepage physics.

Test the two dry cases, followed by September 3 and November 19 if both
finish, mean point stage or mean conductivity improves, and all physics
checks pass. Use unchanged identities only where the full prior trajectory
gives exactly the same commands. Preserve all 233 station-starts, matched
DSM2 comparisons and holding counts. Inspect raw, centered, hourly and
single-reading-level differences, pressure response and any local or
distant >5% lead-band veto. No recommendation without improved stage and
conductivity, robust physical controls, independent support for activation
levels and every previous guard. Retain negative and uncertain results.
No tuning, no forecast reclassification and no operational change.
