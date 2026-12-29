# Can a moving parcel remember the previous turn?

Registered 29 December 2026 UTC after the [scale audit](bend-scales-plan.md).
The old sum of squared turns depended strongly on arbitrary survey
distances. Large intervals can connect points through a bank. Test
a distributed alternative on the original mapped centerline. No
gauges, new observations or forecast accuracy enter this trial.

## Support

Use those same 14 channels, original axis directions and survey
start, DWR combined 10 m bed grid and hydraulic widths. Walk every
straight piece at all grid crossings, their midpoints and at most
5 m spacing. Accept a piece only along its supported portion.
A point at least as high as the water, missing or off the assigned
channel breaks the route. Require positive-length wet portions on
both sides of a turn. Never join gap endpoints. Report the main
1 m water surface and the 0.5 and 1.5 m alternatives, and the
total and longest wet length. Use no invented turn at entrances.
Calculate on coordinates, not on interpolated chord shortcuts.
Keep separate a numerical stress test which splits the same wet
segments on a new grid with spacings 0.5, 1 and 2 widths, each
with four longitudinal offsets. It must preserve every real
turn, including closely spaced ones.

## Two memories and a control

Let t be the unit direction of a downstream tangent and u a
directional momentum proxy. Along a supported path apply

    du/ds = (t-u)/L.

The incoming proxy starts parallel to the reach. On each piece
length d, the remaining mismatch fraction is exp(-d/L). Define
the dimensionless loss proxy K by integrating twice the squared
mismatch over ds/L, including the unresolved downstream tail
as squared final mismatch. Keep that tail as a separately reported
part so the calculation can be rejected where it depends on a
gap or the reach end. In the main comparison average the flow
and reverse-flow K. The full proxy also equals the sum over
all pairs of tangent jumps weighted by exp(-distance/L).
An independent recurrence must agree. Turns of opposite signs
can partially cancel without producing negative loss. For a
single isolated turn K is twice one minus the cosine, nearly
the old squared-angle rule for small changes.

Use L = W and vary it to 0.5 and 2 W to distinguish a real
length assumption from the survey spacing. As a separate
mechanism use jumps in signed angle instead of jumps in the
direction vector. This tests whether a sharp turn is being
mistaken for a small change. Also vary the nominal W to the
previous median DEM width on the same reach.

For an independent pressure diagnostic use the first transverse
mode of the [Delft calculation](delft-pressure-plan.md) in the
slow-current limit. Convolve signed turns with a normalized
two-sided exponential of length W/pi. At a turn, report
W times the filtered curvature. Its sign gives the side of the
outer rise, relative to the channel order, and its magnitude
is the estimated edge-to-edge level difference in units of
U²/g in this approximation. This pressure is conservative. Do
not add it to K. Retain the coordinates of extremes. Exact
flow, bank height and a local pressure coefficient require
independent data.

## Tests and decisions

Require zero loss for straight lines, analytical results for a
single turn and an S, independence from rotation, reflections,
scaling, direction reversal and artificial subdivision to 1e-9
absolute plus relative, nonnegative loss and convergence on a
smooth semicircle. Compare 0.5 to 2 W response lengths with the
same changes in sampling distance in the scale audit. Report
all results. Call a reach numerically usable only with at least
80% wet length at all three levels, an input width of three
bed pixels or more, at least four wet turns, endpoint or gap
tails under 20% of mean bidirectional K and under 25% difference
from using the median observed width. Also require under 25%
spread across the three levels and disclose spread across memory
lengths separately. Compare signed and vector responses and
flag where a single turn supplies over half the isolated
squared-jump cost. No result here validates dissipation, the
assumed length or any marsh intervention. Future simulations
need independent preregistration.
