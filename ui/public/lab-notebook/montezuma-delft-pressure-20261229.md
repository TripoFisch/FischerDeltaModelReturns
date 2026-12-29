# Test whether bend pressure travels ahead through a straight channel

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delft-pressure-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The pressure calculation reduced cross-channel error from 3.65 to 0.49 mm. Simply halving the local pressure at the two bend ends did almost as well.

## Question

Can a finite-distance gravity response explain both ends of the laboratory turn without adjusting its strength to the readings?

## Method

Test constant local curvature, radial velocity laws, a two-sided gravity response and a causal crossing time using the independently prescribed flow and tail level.

## Measured

Differences between measured water levels across the flume, in millimetres. Compare centerline errors separately.

## Results

The two-sided gravity response gave 0.491 mm root-mean-square error across seven sections. Six differences were within the estimated figure-reading intervals. Its largest mismatch was 1.11 mm, 45° into the turn.

No lateral pressure gave 9.44 mm, local curvature 3.65 mm, the potential vortex 3.96 mm and the downstream-only adjustment 3.53 mm. The local rule with half pressure at each endpoint gave 0.497 mm. The 0.006 mm difference between these two leading ideas is far below reading uncertainty.

Both leading rules passed 12 of 16 input variations. Both failed when the alternative larger radius was combined with either greater working depth. The dimensioned primary radius passed across all tested depth and flow assumptions.

## Physics

A bend's outside bank stands higher, with a smaller difference at the entry and exit. The measurements do not distinguish a finite-distance wave response from an abrupt endpoint convention. The pressure scale depends on velocity squared.

## Prediction

Physical flume reconstruction only. These data do not identify field pressure, nor resolve tidal reversal, bank storage or the loss of momentum at real branches.

## Decision

Keep both leading rules for bounded diagnostic transfer at mapped Delta forks. The near tie bars choosing the more complex rule on fit to this flume alone. Leave field settings unchanged.

## Limitations

All observed differences are known. The first marker touches the axis and the papers label the radius differently. No measured pressure comes from the field.

## Reproduction

Run python -Bu delft_pressure.py with the archived Delft observations. The reported summary is in millimetres and individual differences and numerical tests are in metres.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked eight alternatives and sixteen geometry, depth and discharge conditions. Preserved the pressure tie and failure under the alternative radius.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delft-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-delft-pressure-20261229.json)
