# Does refining the salt calculation resolve the Tom Paine sensor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-resolution-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Smaller cells reduced the mean conductivity error at Tom Paine. They failed on two dates and caused a separate change elsewhere through the shared numerical time step.

## Question

What happens when we resolve the physical gauge position inside the first 197 m of channel?

## Method

Divide only channel 185's tracer cells and rerun its complete transport network on identical water. Keep the two established observation positions fixed.

## Measured

Control identity, local and regional errors, mass and concentration, resolution convergence, hold comparison and support.

## Results

The unrefined control reproduced the regional forecast on all six dates. No water grid, gate or station coordinate was changed. Dividing each of the seven cells on reach 185 into 2, 5 and 10 parts gave lengths of 98.30, 39.32 and 19.66 m. Parent tracer mass and both warm-up and forecast conservation passed the numerical limits.

At the existing reporting point, mean error across the five supported starts fell from 472.18 to 369.60, 364.31 and 362.72 µS/cm. At the projected sonde location it went from 572.82 to 514.17, 372.33 and 371.25. November 19 had no original TPP observations. Each finest-grid point improved only three of five comparisons with the current official location and failed 18 lead or whole-window checks.

On November 2 the tenfold result worsened the existing whole-period score by 17.66%. On the final day of October 3 it worsened error by 25.75%. The last refinement moved whole-window errors by at most 2.23% at the reporting point and 1.39% at the platform. Using only the first-cell mean still changed the August score by 7.04%.

Across the same 233 regional comparisons, mean error went from 433.93 to 431.72, 431.61 and 431.66. With tenfold subdivision the network still won 96 of 231 comparisons with holding steady. TPP itself has no matched DSM2 station.

At tenfold subdivision the September run changed another station by up to 15.34 µS/cm and the western comparison by up to 5.82. Even fixed water can change a network-wide tracer clock. The paired clock study separates that mechanism.

## Physics

The location estimates settled under refinement, but a cell average refers to a changing length. Distributing mass into finer cells changes how the terminal mixture affects a fixed observation. This does not verify the terminal sources or the geography of the fine cells.

## Prediction

The average gain failed the station, lead, holding and position requirements for adoption. The network clock effect requires separate attribution.

## Decision

Reject a blind refinement of the operational grid. Retain the physical location and the shared clock as separate research controls.

## Limitations

A narrower sampling cell does not fix the pressure history. These runs reuse the original historical simulated water.

## Reproduction

Keep tp_resolution_preflight.py as the original failing vector-width case. Use tp_resolution.py CASE ARM for tjbase, tj2, tj5 and tj10, separately for each of the six original cases. The adjusted width-vector lookup follows the same channel indices as the restart subnetwork.

Use tp_resolution_review.py tp-resolution-trial oct03,nov02,aug19 tjbase tj2 tj5 and then tp_resolution_review.py tp-resolution oct03,nov02,aug19,sep03,oct18,nov19 tjbase tj2 tj5 tj10.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Before the first calculation, traced the round-to-nearest cell count in the network constructor. Use actual 185 spacing divided by the factor as its target. Dividing the nominal 200 m target would give 34 cells rather than the registered 35. Keep every other target unchanged and assert the exact counts before transport.
- 2026-12-29 · The first control stopped before producing a forecast. A 23-channel initialization subnetwork received all 553 target cell lengths and could not broadcast them. Restrict the target vector to the same channel indices as every other field in the isolated laboratory driver. Keep the initialization equation and unchanged-grid identity threshold. No library edit.
- 2026-12-29 · Completed the finer mesh transfer and controls after checking the unrefined replay. Preserved the lead failures and registered a separate numerical attribution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-resolution-20261229.json)
