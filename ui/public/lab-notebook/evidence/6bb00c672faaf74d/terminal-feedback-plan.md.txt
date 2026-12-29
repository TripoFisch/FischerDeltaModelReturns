# Does terminal water mix inside the model or only at a plotted point?

29 December 2026 UTC. After the [five-minute study](terminal-step-plan.md),
the physical residence calculation helped five dates yet failed on
September's last day. It was only a reader of concentration, with no
change to downstream mass or withdrawn water. The [map](tp-map.md)
places an instrument and pump platform within the first 20 m of a
channel cell 196.596 m long. A numerical junction currently has no
resident volume. Test a different physical limit, in which a source
and withdrawal at a terminal node exchange salt with the adjacent
wet cell before any water leaves. Do not infer new storage. Never
alter a water interval, command, width, known volume, outflow,
inflow, clock or station coordinate.

## Experiments

Keep the six conditional development windows and all legal masks.
Hold the 151 and 152 input labels fixed in the original order and
preserve exactly their original EC loads. Keep every other station
and the same low-water solver. Change salt transfer within the
original transport substep only. Compare the original against
three terminal-volume assumptions. For input rate Q at the node,
unmodified incoming concentration I and pre-step first-cell
concentration C, use an outflow concentration O = I + b (C-I).
Supply Q (I-O) to the adjacent cell's mass rate, ensuring the
node neither introduces nor removes extra load. This includes
Q arriving *from* the same cell on reverse flow. Account explicitly
for the return flux that cancels the face in that direction.
Only apply to the degree-one end, never a through channel.
Constrain b to [0,1].

* Zero b is the unchanged identity control. With b=1 any pump
  draws entirely from mixed resident water and the external source
  completely enters the terminal mobile volume.
* For equal exchange over each substep use V equal to the fraction
  (19.77+39)/196.596 of the instantaneous first-cell water.
  Set b=(1-exp(-F/V))/(F/V), where F=Q dt. This takes the exact
  integrated output of a stirred tank and returns its mass change
  to the cell. Remix with adjacent water after the substep. The
  pocket and cell are not independent storages. Show time-step
  dependence rather than interpreting this as a physical residence
  time under further subcycling.
* For an unresolved lateral bypass, let b equal the same geometric
  fraction independent of the step. This is a limiting parallel
  partition, not a measured split or a fitted optimum. Compare it
  with the fully mixed limit and integrated exchange.

## Verification

First check the conservative algebra on synthetic flows in both
directions, zero turnover, constant salt, nonnegative and bounded
solutions. Measure the net shell balance against actual forcing
and withdrawal, and enforce substep stability conservatively with
allowance for the additional swept load. No active water forcing
change and no recoupling to a different controller. Require unchanged
ordinary substep counts at all times, physical and pointwise
tracer closure to 1 ppm, no negative or nonfinite concentrations,
and original-to-zero identity within 0.00001 µS/cm. If an additional
subdivision becomes necessary, do not promote or score the unstable
arm. Resolve any test implementation issue in a separate labeled
run. Stop undisclosed forcing changes or changed active outlets.

Use historical 2026 August 19, October 3, and November 2 to start.
Include September 3 as the earlier veto, October 18 and supplemental
November 19 with no backfilled inputs. Count unfavorable horizons
and any propagated >5% effect. Retain reviewed controls, every
paired holding and regional comparison, physical location, hour,
single-reading leverage and scale sensitivities as in
[the coupled source comparison](terminal-pair-plan.md). Require
the gain over both corresponding unaltered reports on at least three
dates, lower paired mean, no material lead or holding loss and no
corresponding flow, mass or spatial penalty. Run a doubled substep
sensitivity for a positive contender, against an equally refined
clock control. No competitor claim where the station is unmatched.
Preserve the original model absent independent observations of
exchange. No private, hidden or protected dates or live changes.
