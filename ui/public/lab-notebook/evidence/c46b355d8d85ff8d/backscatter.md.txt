# Does radar detect open water when the clouds clear?

Registered 2026-12-30T15:51:48.886636+00:00 on the 2.1.5 research tree.

Can an all-weather instrument identify Woodland water on separate winters before it is used on the cloudiest flood peaks?

Keep descending relative orbit 42, the only selected track with at least two distinct qualifying training dates available for every held-out winter. The ascending path lacks support. Use coincident optical scenes within 24 hours, no more than 10 cm observed stage change apart. Preserve the exact labels and screening from the optical register. Use a conservative subset with both optical labels agreeing and the cloud buffer, then repeat against all clear delivered QA flags.

Retrieve only public VV and VH gamma-naught backscatter windows over the same 66 by 100 footprint. Confirm 10 m grid and unit support. Use nearest native 10 m centres, aggregate by the median of valid values in each 30 m footprint. Require at least five of nine valid samples and no fill or nonpositive value. Compare radar responses on the original power scale, transformed to decibels only when linear power is supported.

Use other winters only. On each eligible training date take the midpoint between median open-water and dry return. Apply the median of those midpoints. Require at least two dates with 30 observed pixels per class and consistently darker water. Test VV first, VH separately, and their joint average in decibels. Do not use stage as a label. Compare with a static NHD water mask.

Report false wet, misses and balanced accuracy by overpass. Before using any radar-derived mask outside the checked dates require the primary method to reach 70 percent balanced accuracy on every unanimous subset and beat the static water mask on at least three dates, including the highest paired stage. Report all clear QA outcomes, label discord and footprint support. No threshold search on a held-out date.

This independent sensor shares the same ground. Vegetation, double bounce, scan geometry and surface roughness can change the sign. Even a passing radar check establishes a proxy for inundation rather than measured volume or true flood depth.
