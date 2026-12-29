# Does refining one branch make distant salt change because of the clock?

Registered 29 December 2026 after the [six fixed-water replays](tom-paine-resolution-plan.md).
At tenfold refinement on September 3 the largest change outside TPP
exceeded 15 µS/cm although no flow or channel upstream changed.
The current update calculates a single transport substep count from
the greatest fraction of cell water leaving anywhere in one hydraulic
step, divided by 0.9 and rounded up. A small refined reach can
increase that count on the other side of the Delta.

## Split the effect without changing the 300-second water

Use the same six 2026 development dates, prelaunch correction, warm-up,
tracer, rules and reserved-period exclusions. Never use output from
a heavier arm to initialize a lighter one. Study 10× subdivision with
the quarter-hour reporting position fixed. Test October 3, September 3,
August 19 and the unchanged November 2 control first. Extend to the
other two dates if resources allow. Require the unchanged model
control to reproduce every saved time history on the coarser grid.

1. Replay the fine grid through the same routine with the internal
   step count recorded at every water interval. Its complete EC
   predictions, profile and clock must equal the existing fine results.
2. Replay the original grid but take at least as many equal transport
   subdivisions per interval as the fine-grid water-based requirement.
   Never reduce a stable required count. Record any coarser step which
   independently needed more. Require the same counts to attribute
   an effect to spatial resolution alone. Neither the concentration nor
   any reading can set a count.
3. Keep the original adaptive coarse clock, the fine water-driven
   count on coarse, and fine grid. Report signed and absolute changes,
   whole and horizon-specific errors, station support, independent western
   record changes and any >5% vetoes. Compute within each site the
   squared array difference of clock-only relative to total, and the
   squared array difference remaining after matched clocks relative
   to total. Do not add these as if orthogonal. Report both forecast
   and western verification. Check initial state, mass, nonnegativity,
   region-wide results and timing. No holdouts or input edits.
4. Require at least 95% reduction in squared disagreement at non-TPP
   stations on each affected date to call the far signal numerical
   clock coupling. Require at most 5% reduction at TPP to call its change
   spatial. Treat changes below 0.00001 µS/cm as unresolved when entirely
   below the identity tolerance. No accuracy claim based on more
   substeps. This can motivate a separate time-convergence test but
   changes no runtime, ranking or publication.
