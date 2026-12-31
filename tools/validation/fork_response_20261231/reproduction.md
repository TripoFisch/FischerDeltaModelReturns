# Following a tidal timing error up the river

A tidal flow peak and a water-level peak can occur at different times. For the same readings, the analysis asks whether an error in flow phase was already present in the river level, appeared in the way the level changed along the river, or instead appeared in the relation between flow and local level. All factors can reflect more than one cause. For example, an apparent change in the local relation can come from a neighboring channel, a rating curve or a lateral instrument position. It does not establish a local block or device failure.

## What the identity measures

For a harmonic written as C cos(ωt) + S sin(ωt), let A = C + iS. Its magnitude is the amplitude and its angle gives the time of its crest relative to the origin. Denote the three complex values at the same sampled times by Q for local flow, Z for local water level and H for water level at another gauge. Then

    Q = H × (Z/H) × (Q/Z)

Factor changes represent the anchor stage, the path relative to the anchor and the flow relative to local stage. This identity is evaluated separately for observations and each model. It does not fit a boundary correction. Each factor's phase can be added after allowing for complete rotations. For the flow error, substitute the three model factors in all six possible orders. For each order measure each step's contribution in the complex plane. Average the six contributions for each factor. Each average is then projected onto the total complex error. The sum of those projections is the squared complex flow error. A negative share means partial cancellation. Shares can exceed 100% where another term offsets part of the error.

The anchor and path shares depend on the choice of reference, so the decision requires the same leading factor from both anchors. A principal tide represents only a portion of the measured flow. This decomposition does not attribute all error in a hydrograph. The ordinary paired discharge error is reported separately in m³/s.

## Checks and reproduction

Run `decomposition.py PRIVATE LAB216 PROJECTIONS NEW_OUTPUT` with the same controlled station archives and dates as [the location study](../steamboat_projection_20261231/plan.md). Run `verify_response.py` on the copied aggregate tables. Synthetic tests isolate each factor in turn, then recover known signals on a gapped clock. The broad support table enumerates every date and station. The stability subset uses the intersection of eligible dates across that model’s anchor choices, temporal designs and all station positions. When comparing between models use the full common mask, or first confirm the same dates in each stable subset.

Uncertainty radii are calculated from the waveform's sensitivity to deleting a contiguous day of observations. They describe sampling stability only. A bias common to a sensor and all of its dates could survive those screens. Harmonic amplitudes are in the units of the underlying reading. The phasor angle is given in minutes of the lunar semidiurnal tide. Station positions, tidal periods, support and clock restrictions come directly from the registered six-date studies.
