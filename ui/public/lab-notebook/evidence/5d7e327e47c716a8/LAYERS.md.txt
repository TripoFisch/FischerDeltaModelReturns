# Check storage interpolation and vertical exchange separately

The initial 12-hour bounded centred correction helped San Pablo but lost to holding steady for salinity across the larger footprint. We also found that in the manufactured linear-rate case the net unmatched volume over two short steps was zero while its concentration-weighted total was not. The initial scalar amount was 3 units. The result was 3.0013081395 units. With prescribed linear volume, the first and second steps had balancing water adjustments at different concentrations. The ledger accounted for them. The original test incorrectly expected equal scalar mass without requiring the individual water adjustments to vanish.

## Causal water alternative

Retain linear water and its full scalar ledger as the original control. For each 30-minute interval also try preserving a constant residual rate while the normal rate changes linearly. The exact change to linear volume at fractional time z is half the interval duration times z(1−z) times the change in the instantaneous net outward rate. This describes the same issued hydrograph, with no tracer target involved. Check positivity. If it overshoots the supplied volume range, retain only as much curvature as preserves a monotone interpolation. Verify the manufactured ramp, signed residual rate, extrema and clock. Quantify how often restricting curvature matters and how much the apparent storage term changes. Repeat the original continuous and restarted trajectories including at doubled temporal resolution.

## Layer alternative

Retain two contiguous groups of ten original sigma layers, and a four-group extension where practical. Project each group’s velocity on the same original pressure medians, retaining opposing directions when selected. Use the same starting profiles and times as before. Preserve every signed column rate within 1e-6 m³/s. We have no native vertical flux or observed system boundary profile. Compare two explicit hypotheses.

1. Allow independent, local water and tracer adjustments in each layer. Track their absolute magnitudes. This gives the scale of continuity errors when vertical transfer is missing.
2. Impose no transfer through the surface or bed. Assign each layer its volume share of the unresolved column source. The remaining imbalance fixes a signed water transfer across every internal layer boundary by summing from the surface. Transport tracer with the donor water, retaining a separate bounded high-order test. Verify every layer and the whole column. Record limitations from missing turbulence and unknown exterior composition.

Apply identical rules across geographic regions. Keep clocks fixed between like treatments. The reference for scoring remains the full source depth mean on the same pressure volume. Also score the active vertical groups against their matching projected concentration, without rerunning any held-out gauge test. An evolving layered comparison must beat the simpler depth mean broadly to justify further use. Retain cases where the stationary initial field wins. No published change or claim of a real forecast improvement.
