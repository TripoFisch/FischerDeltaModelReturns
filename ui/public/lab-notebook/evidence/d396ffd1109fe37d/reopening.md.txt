# Can a barrier avoid reopening while its close signal is still active?

Registered 27 December 2026 UTC on d69ad29fce422a1f01d8dda2f08b080d84a97fee.
In the [transition trace](barriers.json) the lagoon repeatedly reopened
a barrier even while the level at Punta Salute remained above the
same closing threshold. That can create a second closure after just
one 180-second model step. With runoff, Chioggia did exactly this on
20 December. The first two routes were retained as controls. The joint
release failed. Do not reinterpret the earlier result.

## Single proposed rule

Only in the four Venice barriers require all original closing signals
to clear before reopening. Keep the existing minimum time shut and
the same difference in water levels needed for reopening. Never
prevent a triggered closure. No new fitted parameter, change to the
initial water, geometry, trigger level, steric head or choice of dates.
Do not apply this rule by default to any other region.

Use both previously frozen configurations with the original and
cleared-signal rules, a total of four configurations. Use the identical
[paired simulation](paired.md), from 16 December through 29 December
09 UTC, same snapshot, drivers, checks, 180-second steps and saved
operations. Keep each original gate sequence as a separate control.
Require exact matching to the prior logs and any changed rule to close
only at active triggers, never open against an active trigger or adverse
head, and to honour the minimum hold period.

## External operation comparison

The [Venice Lagoon Authority register](https://www.autoritalaguna.it/operativita-m-o-s-e/)
records **one** operation across all inlets on each of the mornings
of 20, 21 and 22 December 2026, numbers 167–169. Reported durations were
380, 270 and 238 minutes for each inlet. Its guidance estimates hydraulic
effect about 25 minutes shorter. Freeze hydraulic durations at 355, 245
and 213 minutes. Compare total closed minutes for each inlet on the same
local date UTC+1. Use each Lido array separately against the common Lido
record and average their absolute errors so the inlet counts once. Show
the result for all dates. A duration is not a start time and an account
of one operation cannot establish the exact movement of each leaf.

Report the sum of absolute daily count discrepancies per array and
absolute duration errors per inlet, the number of rapid repeat closures
within 60 minutes, any unrepresented operations in the simulation, and
every worsening comparison. Restrict the comparison to the dated events.
They fall in the earlier warm-up, so results are diagnostic. The same
events prompted this investigation. They are not independent confirmation.

## Stop and decision

Require fewer rapid repeats, lower overall duration error, no increase
in count discrepancies or new operations outside those dates, and no
increase in mean duration error at any inlet under either flow input.
Require all original flow, depth, salt, station and file tests, and
compare routed versus unrouted under the new rule for operation changes.
Keep both changes out of production until confirmed on independent
dates with real records, even if this diagnostic succeeds. Do not use
the diagnoses to retune thresholds. No fish or forecast skill claim.
