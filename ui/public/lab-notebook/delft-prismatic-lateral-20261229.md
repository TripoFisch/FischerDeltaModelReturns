# Can longitudinal dispersion across a wide channel close the field gap?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-lateral-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Applying steady-channel dispersion to tidal reaches overshot. Allowing for finite lateral adjustment barely changed the reference.

## Question

The Delft tank has rigid parallel walls. Eddies and secondary currents cross wide, often converging, estuaries with very different time scales.

## Method

Keep the eight-layer solution and add separate conservative implicit horizontal diffusion of salinity in each layer. Use the native steady-width dispersion scale as an upper-stress case, and independently a first lateral relaxation mode with exchange time W²/(π²×0.15 H u*) and response reduced at the tidal frequency. Use only earlier prescribed geometry and tidal currents. Compare the total flow budget, salinity reach and edge support with 160 tides and the unchanged controls.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case. Preserve all original counts, step failures, grounded assumptions and missing observation types. Use separate result tables for settled and provisional cases.

## Results

In the 23 usable field settings at 250 m, steady shear dispersion gave 32.55 km absolute error and +32.12 km bias versus 24.64 and −24.64 without that extra exchange.

Frequency-limited transfer gave 24.53 km. It improved 22 paired settings but usually by very little. Equal-estuary error changed from 25.07 to 25.00 km.

## Physics

The steady assumption needs time to cross the full width. Tidal reversals can occur before that happens.

## Prediction

Counting wins alone would overstate this method's usefulness.

## Decision

Do not apply the steady formula to every channel. Test resolved section support separately.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

Development sensitivity. Earlier field data are known. All width and storage coefficients are scenarios, not calibrated measurements. No inference about actual marsh geometry, Bay accuracy or operational forecasting from a better tank result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-lateral-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-lateral-20261229.json)
