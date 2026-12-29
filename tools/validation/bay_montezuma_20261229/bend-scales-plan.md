# Does the mapped turn survive changing the survey distance?

Registered 29 December 2026 UTC. Earlier pressure runs estimated
a bend loss over intervals one channel width long. The four
offsets in turning-costs.json varied the starting distance,
not that width. Test other distances before proposing further
changes. No calibration, new replay, protected dates or field
response data. This is a geometric uncertainty test.

## Scope and source

Use the same hash-verified DWR Delta 10 m combined bed and
land surface, projected model axes and release input sections.
Inspect the seven prior channels 511, 512, 513, 515, 516, 517,
522, and the upstream supply and cross-channel routes 470,
465, 474, 476, 463, 462 and 477. The second request for
522 is a common control. Begin 511 at its previous narrow
entrance. Use the same represented one-metre-stage hydraulic
mean top width per channel. Compare the nominal map label
and independently closed DEM transects where those are
supported. If physical width tables are missing, mark this
and retain only separate nominal estimates.

## Distances, support and scaling

At 0.5, 0.75, 1, 1.5 and 2 times width, use four longitudinal
offsets of zero, one-quarter, one-half and three-quarters
of the interval. Smooth positions over one interval as in
the previous calculation, then independently hold the
smoothing window fixed at one width to separate its effect.
Require the earlier unfiltered one-width calculation to
reproduce the previously recorded geometric losses. That
comparison only checks implementation. The estimates
**must** require continuous wet support.

Check every center and chord between adjacent centers.
Require a finite mapped bed strictly below 1 m, with
separate 0.5 and 1.5 m screens. Trace all grid cells
intersected by the line, and reject shortcuts if a sampled
point is nearer another mapped channel or is more than
half the local representative width off its own channel.
Check at least every 5 m as well as the centers. Keep
unsupported segments and the cause for exclusion visible.
Do not interpolate turns across gaps. Require both
adjacent segments before counting a turn. Flag high
inundated flats, missing axes and intervals too small
relative to the bed survey. This geometry test cannot
prove year-round hydraulic connection.

Compute signed and absolute radians and the sum of
sin² of the incremental heading change. The raw sum
is expected to change with interval. Also report the
small-angle curvature cost weighted by width over
interval and the corresponding whole-reach Manning
equivalent. Compare on common length where valid,
requiring at least 80% usable internal stations at each
scale, at least four supported turns and positive cost.
For descriptive agreement, require a range no wider
than 25% of the mean across the five normalized
four-origin estimates, no more than 25% spread across
offsets at any distance and persistence with both
smoothing conventions. Report even failed or ambiguous
comparisons. Where those criteria fail, do not describe
a single coefficient as independently surveyed. Only a
new experiment can test the flow consequence.
