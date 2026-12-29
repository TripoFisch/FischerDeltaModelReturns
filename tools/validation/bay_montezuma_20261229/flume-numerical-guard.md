# Numerical guard before any measured split was scored

29 December 2026 UTC. The still and equal-depth checks succeeded.
In the artificial unequal-tail water test (2 mm difference on two
2 m acrylic limbs), the computed reversal changed outlets when
the levels were swapped. The two signed branch shares were
−35.762% and 135.759%. They did not settle to the required share
tolerance by 240 seconds. The native solver held both levels
exactly and preserved junction continuity. This is a warning
against equating hydrostatic pressure across a fast junction with
unequal downstream levels.

Keep the original control receipt, tolerances, geometry, duration
and all rejection rules. Following a failed numerical guard the
driver may still collect the three measured experiments as
diagnostics. Mark **every** alternative as ineligible regardless
of its apparent fit in the data. Do not infer that the observed
split reverses. Do not drop the artificial case or round the
simulated limits into a pass. The unequal outlets in the real
apparatus are separately measured, so a failure of this synthetic
test does not eliminate the value of a source-level comparison.
