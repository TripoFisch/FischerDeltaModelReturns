# Which channel shapes conserve the water used by the hydraulic solver?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/branch-quadrature-20261231.html) · Forecast scoring · 2026-12-31 · completed

The earlier geometry conserved the area under its registered integration rule but could change native storage by up to 3.88%. Rebuilding the transfer with the actual hydraulic weights conserved water at all five levels and all six sloping starts.

## Question

Does a fixed-stage grid transfer match the native solver’s actual quadrature, and can a corrected transfer protect both branches at all original elevations?

## Method

Recover the original Simpson tables and withheld results exactly. Apply the defined native weights of 1/4, 1/2 and 1/4 to those same profiles and inspect the installed solver’s water volume at each level. Preserve the original tables.

Test two new profile transfers. The continuous method mixes adjacent virtual sections linearly. The block method distributes each original area contribution to neighboring sections in sequence. Require exact conservation for every tabulated width and perimeter. Recheck unresolved sections, endpoint identity, measured contractions, roughness, adjacent channels and elevation reference.

Use isolated copies of each reach to read native volume before any steps. For the six approved starting surfaces preserve each original solver point, applying a bounded smooth correction to new interior points only. Independently integrate wetted depth from the same tabular geometry.

## Measured

Relative and absolute native storage discrepancy at uniform water levels, maximum correction on sloping starts, withheld geometry error and integrated resistance relative to grid-only controls.

## Results

Under the installed solver the earlier profiles had maximum relative volume differences of 3.877% on Sutter and 2.373% on Steamboat. The largest absolute discrepancies were 8,892 and 24,900 m³, respectively. The original static screen did not advance to hydraulic trials.

Both corrected transfers passed all five water levels and all 96 sloping start checks across methods, reaches and controls. The largest relative difference was below one part in a quadrillion. For the continuous transfer the internal adjustment stayed below 0.30 mm on Sutter and 0.17 mm on Steamboat. The maximum permitted adjustment was 20 mm.

For the continuous distributed sections, Sutter’s error across three withheld cuts fell from 48.38 to 45.37 m² and Steamboat’s across twelve fell from 18.30 to 17.15. Resistance error in billionths of s²/m⁶ fell from 0.461 to 0.432 and 0.564 to 0.552 respectively. The block alternative improved area but increased Sutter resistance error to 0.479.

At 1.5 m the continuous distributed representation raised integrated resistance by 2.15% on Sutter and 3.16% on Steamboat against the corrected refined control.

## Physics

Conservation depends on the weights the solver actually uses. Matching an integral under a different rule can silently change storage. With the native rule the small signed correction compensates only for the real initial surface slope. No water-level or discharge observations were used to derive it.

## Prediction

Both corrected grids are numerically usable. The primary continuous transfer improved these withheld cross sections. They are from the same historical map, with only three held cuts at Sutter. An independent discharge test is still needed.

## Decision

Allow only the already selected continuous transfer into the registered hydraulic comparison. Preserve the block transfer as independent geometric evidence. Keep the earlier Simpson profiles out of all hydraulic interventions.

## Limitations

The independent code check reads the installed binding before stepping the isolated sections. It does not show numerical stability after coupling or validate model forecasts.

The initial volume check applies separately to each reach. Later water surfaces can differ. Distributed sections change resistance and storage along the reach even with the same total water.

## Reproduction

Run fourpt.py with the original source archive and a fresh folder as described in reproduction.md. Run fourpt.py without arguments to validate all published control tables.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Allow only the already selected continuous transfer into the registered hydraulic comparison. Preserve the block transfer as independent geometric evidence. Keep the earlier Simpson profiles out of all hydraulic interventions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/branch-quadrature-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/branch-quadrature-20261231.json)
