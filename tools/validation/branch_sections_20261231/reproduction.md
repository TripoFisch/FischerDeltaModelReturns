# Keep the water account fixed while changing the narrowing and widening

The surface and catalog sources are the same as [the position audit](../steamboat_mapping_20261231/sources.md). The hydraulic driver reads the original sections in metres on a common bed grid within each of the two monitored channels. Pressure, free surface, gate operations and all hydraulic tests are outside this static screen.

## Correction before hydraulic testing

The [native hydraulic solver](../../../crates/fdmr-math/src/saint_venant/mod.rs) uses the FOURPT rule with weights of 1/4, 1/2 and 1/4 for upstream, central and downstream sections. The original static study used Simpson quadrature. These two integrals can disagree after refinement, even for a flat water surface. The figures and archived protocol below refer to the original static method. The branch-quadrature-20261231 study tests the actual solver separately. No profile from this static screen was used in a hydraulic intervention.

## Why this interpolation

Each original numerical interval has an upstream end, a center and a downstream end. The original static screen integrates their contributions with Simpson weights of 1/6, 2/3 and 1/6. Refine Sutter to six intervals and Steamboat to eighteen, keeping the three equal subdivisions of each original interval aligned with exact nodes. A triangular upstream weight starting at one and falling to zero over the first third integrates to 1/6. Use its mirror at the downstream end. The center receives what remains. This creates nonnegative mixtures, preserves the original edge sections and exactly recovers the integrated coefficients of all three donors. It can also alter how quickly the original sections change in space. The grid-only case tests this effect separately.

For each usable internal position divide the surveyed area at 1.5 m by that of the grid-only shape. Use the resulting ratio to redistribute only the interior contributions of each donor. Normalize each donor's changes so its Simpson-weighted total stays unchanged. Do not alter contributions at the outer endpoints or where a survey cut could not be resolved. At each measured stage the total width, area and wetted perimeter before and after redistribution must agree. Equal weights on every ordinate on the common elevation grid extend this requirement throughout the piecewise-linear table. This identity describes uniform water levels. A separate test is required for a real hydraulic start where the surface is sloped.

The geometric resistance factor is the ratio of integrated Manning resistance between the distributed and refined grid-only sections. The original, unrefined geometry with its Manning coefficient multiplied by the square root of that factor is a distinct, deliberately coarser test. That factor does not estimate bed composition.

## Checks

Run `section_scan.py ARCHIVE_BASE NEW_OUTPUT` using the same sibling validation modules and the source archive from the position audit. The code itself checks every elevation knot. Transfer the aggregate tables to the study and run `verify_geometry.py` for the topology, section and holdout records. The position screen flags points outside the wet profile or no more than one terrain pixel from its banks. The 1.5 m level is an absolute reference surface, independent of a local tide datum.

Every third resolved cut is held out for the separate static test. Missing cuts retain the grid-only profile. Comparisons use only observed locations. The geometric resistance column uses n²P⁴⁄³/A¹⁰⁄³, where A is wetted area and P is the wetted perimeter. It gives friction slope per discharge squared. End results are in s²/m⁶. Report this geometric diagnostic separately from actual measured current errors.
