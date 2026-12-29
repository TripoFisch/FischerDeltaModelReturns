# Could a distributed pressure wave explain the inlet gauge?

Registered before the new phase calculation, 29 December 2026 UTC.
Keep both simulated ends of the east approach fixed. Use the six
conditional 2026 starts in the [section study](pressure-plan.md).
Use only the fitted 12.4206012-hour component, with exactly the
same gauge, date, mask and lead on each comparison. No new dates,
measurements, training, protected data or operational changes.

## Dynamic alternative

Represent each recorded inlet level as a phasor relative to its
observed phase, using amplitude and signed lag with exp(-i omega t).
Verify the complex interpolation against the archived midpoint
and ±50 m values within 0.000001 ft. Use the new stage solver only
between the two ends. For harmonic surface H and flow Q at coordinate
x, increasing landward, integrate

    dH/dx = (i omega - r) Q/(g A)
    dQ/dx = i omega B H

A and B come from the earlier east survey. A representative nominal
water level is 1 m. Preserve all failed support, test both other
levels and four directional offsets, and use a 2 m interval with
1 m convergence on the original trace. A frictionless case tests
whether the finite wave travel alone matters. Compare a harmonic
linearization of quadratic Manning loss, r = (8/(3 pi)) g n² |Q|
divided by A R^(4/3), with n equal to 0.025. Stress at 0.020
and 0.035. These coefficients are assumptions, not fitted values.

Require an analytical, frictionless, uniform-section agreement
within 0.000001 m, still zero state, endpoint closure to 0.000001 m
and finite solutions. Check the nonlinear friction iteration to
relative change 0.000001 or smaller without using gauge error.
Flag Froude numbers above 1 or velocity amplitudes incompatible
with small-depth assumptions. Compare incoming amplitudes with
the original modeled inlet range, explicitly a proxy. A fit
that implies implausibly large flows cannot support adoption.

Score complex vector mismatch in feet, separate from total phase
and the actual full-record centered score. Compare original and
new geometries with the same operator. Require lower DBI vector
error on at least four ordinary starts, no supported period worse
by 5% and sign consistency under geometry, resolution and roughness
challenges. DBD is still represented by the original west surface.
Reject the mechanism if it damages DBI or cannot represent the
assigned storage. Treat the result solely as a local harmonic
diagnostic. Unlike the prior full-network comparisons, this cannot
test how changing water storage would alter salt or controller
operation. No change to the forecast or the original maps.
