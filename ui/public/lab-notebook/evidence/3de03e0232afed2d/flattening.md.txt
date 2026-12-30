# Can older floods recover a missing range of bank activation levels?

Registered 2026-12-30T15:56:00.075294+00:00 on the 2.1.5 research tree.

When one survey height covers most of a floodway, do earlier wet and dry visits reveal where different water levels actually activate the ground?

Keep the same Woodland scenes, matched stage values and 10 m survey medians. Define the unresolved area as samples rounding to 3.89 m, the documented plateau. Retain the surveyed controls, static polygon, the single offset learned from other winters, and a fixed mask at every pixel wetted on more than half its earlier clear views. For 2023, the other two winters are strictly earlier. Reverse calendar folds are explanatory only.

On each eligible 30 m footprint use other winters only and require at least three clear observations. Consider the midpoint between each adjacent training stage plus endpoint sentinels 1 cm below and above and the original 3.89 m. Select the wet-above threshold minimizing dry and wet disagreements, breaking ties toward the original plateau. Keep the original where measurements are inadequate. Apply only to flattened 10 m samples in the footprint. Compare direct occupancy with connected paths, a three by three median of thresholds and secondary NHD source polygons.

Treat fitted numbers as activation levels, never as bathymetry. Force surveyed barriers closed and test a no-new-path condition above each connected seed. Compare stage conservation, whether non-flat masks change indirectly, unsupported extrapolations and flood and dry limits. Shift predicted levels by plus and minus 12 cm independently of the training labels.

Require fewer QA errors than original connected, static and learned scalar-offset tests for every excluded winter, fewer in the strictly forward 2023 case on matched spectral support and no aggregate harm at high or low flows. Analyze fails and bilateral uncertainty. Report learned span and nonphysical barrier or volume effects. No release decision can follow without another site and actual volumes.

Water stage, topography, shadow, haze, local roughness and stored water co-vary. A useful activation threshold is not a recovered ground survey. Temporal overlap among scenes limits effective sample size.
