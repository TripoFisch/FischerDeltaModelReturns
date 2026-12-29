# Which current should set the bed stress when the tide turns?

Registered December 29, 2026 UTC before evaluation.

At slack water the average current can be zero even while the lower layers are moving. Can near-bed motion explain why the moving layers get the travel closer but miss the inland limit?

Keep the eight moving layers and mixing memory of variant 14. In variant 17 use the bottom layer speed to drive turbulence with the original relaxation time rule. In 18 replace the linear bed term by semi-implicit quadratic resistance using the last accepted bottom speed. In 19 apply both changes. Use the original Chézy coefficient throughout as a sensitivity scale, with no fit to concentration or endpoints. Reuse the 35 original density, moving and memory controls on both grids and rerun case 4 for agreement. Test zero salt and zero density contrast.

Score the same 35 maximum and 32 minimum and swing distances per grid in prototype kilometres. Require all settled and bounded, mass and volume checks as before, all three errors below density control 6 on both grids. Report tradeoffs against 14 as well. Keep all failures in the record. Do not transfer any coefficient to the Bay.

The bulk Chézy coefficient does not identify local bed roughness. The lower layer speed is an experimental proxy. This changes only the division of prescribed flow by depth and the salt it carries. Endpoint data from a previously studied flume do not establish the field velocity profile.
