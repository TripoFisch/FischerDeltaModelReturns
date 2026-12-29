# Can one short reach change remote salt through a shared transport clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-transport-clock-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Every apparent effect at the other stations came from the shared transport time step. The large change at Tom Paine itself came from dividing the cells.

## Question

When only reach 185 gets finer tracer cells, which apparent effects are actually changes in time subdivision?

## Method

Hold all hydraulics and reporting times fixed. Compare matched fine and coarse transport clocks to the original water-dependent rule.

## Measured

Substeps, full series, station RMSE and lead vetoes, local and remote squared discrepancies, warm-up and forecast balance.

## Results

Each tenfold replay reproduced the earlier station series, western comparisons, profiles and timestamps exactly. All six coarse replays could use the identical transport substep counts without violating the local minimum required for stability.

On November 19 the short cells added 6,699 transport substeps across 1,164 of 6,048 hydraulic intervals. The change peaked at 17.05 µS/cm outside Tom Paine. On November 2 the count never changed and there was no remote effect.

At every non-TPP station, including the separate western comparisons, fixing the numerical clock removed all disagreement between fine and coarse grids. The maximum residual was zero. At TPP the remaining squared difference was 99.9986% to 100.0133% of the original across the six dates. This ratio can exceed 100% when two changes partly cancel.

Across 233 station-starts the original mean error was 433.925 µS/cm. Increasing only the original grid's time subdivision gave 434.008. The fine grid gave 431.659. All had 96 wins in 231 holding comparisons. The clock alone produced no >5% vetoes. The fine grid still had 18.

## Physics

The tested transport update advances all cells with the most restrictive water-dependent count in the network. Identical remote results under the matched clock isolate a numerical consequence of local refinement. They give no evidence for a rapid physical connection between these stations.

## Prediction

The more frequent clock alone did not improve regional error. The local spatial effect survived at fixed time resolution but still failed the measurement checks.

## Decision

Use matched substep counts when attributing future remote changes after local grid refinement. Keep the published grid and time control.

## Limitations

A numerical identity test does not validate a preferred time step against real measurements. Conditional dates are already examined.

## Reproduction

Reproduce tjbase and tj10 from the nested-grid study. Run tp_matched.py CASE for oct03, sep03, aug19, nov02, oct18 and nov19. The recorded fine update and the matched coarse control must satisfy the same minimum throughout.

Run tp_matched.py review oct03 sep03 aug19 nov02 oct18 nov19. The step receipts contain count histograms and checksums of the private histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Repeated six full fixed-water controls and matched the actual tracer clock on every update. No solver change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-transport-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-transport-clock-20261229.json)
