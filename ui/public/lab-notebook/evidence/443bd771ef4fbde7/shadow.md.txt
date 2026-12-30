# Can actual channel bends change how much of the water is shaded?

Registered 2026-12-30T15:46:19.224555+00:00.

Does the height of an idealized bank combined with the mapped orientation of the water improve the timing and amount of solar uptake compared with open water?

A low sun nearly aligned with a channel casts little shade across it. The same sun can shade a wide strip when crossing the banks. A reach may include several differently oriented bends.

Use only geometry.json from the frozen grid archive with the earlier Turner area digest. Match the complete bank-to-bank direction evidence by channel number. Measure every nondegenerate segment direction in east and north, average by segment length and bin angles to the nearest five degrees. Use channel surface divided by channel length as the changing width. Omit unsupported lines from shade only, report their share. Require matched lines covering at least 95% of modeled wetted surface. Do not adjust any hydraulic area or use post-issue measured levels. Bank height is the previous two-metre sensitivity, never a field measurement. No tree canopy is assumed.

Keep the existing six percent albedo and sky exchange outside the direct shadow, deliberately isolating the extra beam geometry. Treat the cloud fraction as diffuse share. The shadow from the up-sun bank across a channel is the height times the magnitude of the horizontal solar component normal to each segment divided by the upward component. Cap by section width. At night the incoming flux is zero. Remove the blocked share of direct shortwave from the water. The primary shadow uses the mapped bearings. A null rotates all bearings ninety degrees. A second null distributes each channel equally across all directions. Report directional evidence only if the primary improves both solver and point errors against both nulls as well as passing the common tests. Record heat closure, area-weighted shading, mapped support, missing line IDs and the effect on mean error in both regions. Shore heat is not returned in this experiment.

See [shared controls and decision criteria](design.md).
