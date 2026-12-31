# How much slough resistance survives an exactly conserved change of grid?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/branch-sections-20261231.html) · Forecast scoring · 2026-12-31 · completed

The static Simpson calculation reduced withheld area error on both branches. It does not establish conservation in the hydraulic solver. A separate native volume check is required.

## Question

Can surveyed in-channel contractions in Steamboat and Sutter be represented without altering the junctions or importing adjacent river storage?

## Method

Recheck the upstream and downstream nodes, adjacent arms, lengths and datum before changing the interior. Give Sutter six intervals in place of one and Steamboat eighteen in place of two. Keep the original endpoint sections and the same Simpson integral at each uniform surface. Preserve all weighted width and perimeter ordinates independently.

Compare a change of grid alone, a redistribution over resolved internal positions and a reach-equivalent friction factor. Derive factors from the fixed 1.5 m NAVD88 survey, then check the entire profile and the five predeclared levels. Reserve every third resolved transect for the separate static test.

An initial literal midpoint comparison failed after projecting a geographic line to the map and back. The largest fraction discrepancy was below four parts in ten trillion. Use the same one-part-in-a-trillion position check as the other mapped chainages. Keep the numerical model’s midpoint exactly one half.

## Measured

Integrated and paired section area, width and resistance, the withheld transect errors at both sites, channel graph identity and the gauge coordinate relative to each mapped bank.

## Results

Under Simpson quadrature at 1.5 m, Steamboat’s conserved mean area was 247.72 m² and Sutter’s 277.51 m². No reach length, endpoint, connection or fixed-stage Simpson integral changed. Relative to the refined grid alone the distributed shape increased integrated resistance by 3.20% at Steamboat and 2.09% at Sutter.

Across twelve withheld Steamboat cuts the area error fell from 18.30 m² to 16.59 after refinement and 15.79 after redistribution. Resistance error fell from 0.564 to 0.530 and 0.516 in billionths of s²/m⁶. On the three Sutter cuts the related area errors were 48.38, 47.40 and 45.85 m². Resistance error rose from 0.460 to 0.501 and 0.487.

The current Steamboat operator point was within one terrain pixel of a bank at the lowest reference level on both lines. The historical federal points on both arms were near or outside the mapped profile in all ten line and water-level combinations. Those flags are location uncertainty, not failed instrument tests.

## Physics

An exact area integral under a chosen scheme can still disagree with a different integration rule in the hydraulic solver. Inspection of the Saint-Venant storage routine before any hydraulic transfer showed that the model weights the upstream, middle and downstream sections by 1/4, 1/2 and 1/4. This screen was registered and run with 1/6, 2/3 and 1/6. Its unchanged results apply to that geometric calculation only.

## Prediction

The held-cut comparisons are mixed and the registered weighting does not reproduce the native storage rule. These profiles cannot establish a gain in hydraulic or predictive accuracy.

## Decision

Keep the original static evidence. Block hydraulic transfer of these profiles. Test a separate conservative scheme against the actual solver and all original elevations before the branch-dynamics experiment.

## Limitations

One measured area ratio per interior position redistributes full profile contributions. The resulting shape is a conservative perturbation, not a new bathymetric survey. Row coverage and unresolved normals are retained. The alternative resistance factor applies only exactly at the selected reference level.

The 10 m terrain cannot verify the meter location or resolve each bank. Current Steamboat gauge zero remains unconfirmed. Equal-stage volume conservation does not establish conservation under a longitudinal surface gradient.

The original Simpson-based screen uses different longitudinal section weights from the installed solver. It is a diagnostic only.

## Reproduction

Use reproduction.md to recreate the static test. Run section_scan.py with the original controlled archive, then verify_geometry.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the grid-only control, the distributed geometry and the derived equivalent case for the already registered branch-dynamics diagnostic. Leave every operating section unchanged.
- 2026-12-31 · The branch-quadrature-20261231 preflight identified the different native storage weights before any solver intervention. This supersedes the earlier decision to transfer these profiles. Keep the original protocol, tables and static calculations intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/branch-sections-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/branch-sections-20261231.json)
