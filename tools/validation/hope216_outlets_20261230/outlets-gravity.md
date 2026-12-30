# How much water cannot leave through a passive outlet?

Registered 2026-12-30T18:35:07.015705+00:00 on the 2.1.5 research tree.

On the mapped storage curve, how much of the inferred decline is below the lowest sampled receiving level even with an unlimited one-way outlet?

Use archived BEN hourly spot levels and independent fitted levels on each training half in the three historical intervals. Use the exact acquisition times and a fixed UTC minus eight clock convention. Repeat after moving the clock one hour either way. Count open intervals, gaps and the largest gap. Use no interpolation to claim coverage.

Give a hypothetical passive path its best sampled receiving level for the whole interval and zero friction. At that minimum, compute the volume above hydraulic equilibrium and the volume below it. Integrate the ideal lift work for the latter with the exact storage curve. Repeat with a local tailwater 0.30 and 0.60 metres lower, then solve for the shift needed to finish entirely by gravity. Also allow unobserved hours to have arbitrary levels with finite 300 and 780 cubic feet per second caps taken only as engineering comparison scales.

Test conservation, zero and equal levels, a synthetic constant basin area, translation invariance and bounds for arbitrary gaps. Treat a second gravity path, infiltration or evaporation as possible competing terms.

Report minimum passive shortfall, gap sensitivity and ideal work conditional on the removal reaching that receiver. These do not estimate actual pumping.

A point gauge can miss low tides. Its datum, position and sampling cannot establish local outlet conditions. Actual work could be lower if water leaves by other paths.
