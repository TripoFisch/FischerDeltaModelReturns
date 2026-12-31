# Reading the native storage check

The [Saint-Venant implementation](../../../crates/fdmr-math/src/saint_venant/mod.rs) defines the endpoint and midpoint weights. The [section code](../../../crates/fdmr-math/src/saint_venant/section.rs) integrates width against elevation. At each interval the water volume is interval length times 1/4 of the first section area, 1/2 of the middle area at the mean endpoint water level and 1/4 of the last area. This differs from the Simpson geometry comparison retained in [the first section experiment](../branch_sections_20261231/plan.md).

## Independent methods

For a reach with n intervals there are 2n + 1 virtual sections. The full-reach normalized weights are 1 / (4n) at each outer endpoint and 2 / (4n) at the interior sections. In the continuous method, a section at any new position is a linear blend of the bracketing original virtual sections. Each original midpoint is present on the new grid, so its integrated contribution is unchanged. The block method assigns the old volumes to consecutive new positions from upstream to downstream, splitting a contribution only where required by the new weights. It is a separate check of the effect of shape, without extrapolating positions beyond a mouth.

In both methods the original redistribution algorithm is retained. It scales a donor profile among the positions in which it participates in proportion to the resolved section demand. Each donor's total contribution remains fixed. The hydraulic integrations use the FOURPT weights throughout. The original geometric screen's numbers are independently regenerated for comparison.

## Native checks

For each reach an isolated copy with two fixed boundaries is given the unmodified native profile and its new counterparts. The installed solver's own initial water volume is read as double precision from the channel point output before any timestep. An independent calculation clips the linear section tables to the active depth and integrates the wetted area. It checks that volume at five common levels and the true initial water surfaces from the six approved starts. The diagnostic never steps these isolated channels forward.

A sloped starting water surface introduces a correlation of local water level and local width. A small change in initial volume can remain even when the equal-stage integral is exact. The optional correction is a square of a sine over each original interval, multiplied by one coefficient found by bisection against the original water volume. Every old water-level point and all inflow and outflow values remain fixed. The coefficient is bounded by 0.02 m and is never calculated from a station reading. If a solution cannot be bracketed, the transfer is ineligible.

## Reproduction

Use the original controlled input and sibling validation modules in the same Python environment as branch-sections. Run `fourpt.py ARCHIVE_BASE NEW_OUTPUT`. Copy the aggregate tables, then execute `fourpt.py` without arguments. The receipt identifies the loaded binding module along with the previous section-screen tables. Retain all cases. The static screen never selects a grid according to a station score.
