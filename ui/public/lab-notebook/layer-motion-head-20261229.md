# Does the salt contrast across an estuary explain the different flood and ebb reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-head-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A measured east–west salt difference reduced layer velocity error in nine of nine second fortnights versus friction alone. It explained only a fraction of the inland current near slack.

## Question

A persistent pressure difference can move the lower water inland even as the tide reverses. Can we anticipate the signed separation of the two depth halves from the measured gradient, water depth and mean current without fitting a delay?

## Method

Use the published upper and lower ADCP bin records from the companion bed study in August 2013 and the three USGS monthly surveys in 2021 and 2022. Use hourly or event CDEC specific conductance at Martinez and Mallard Island across the sampled reach. Preserve UTC conversions and a pre-period day, station identity, provider flags, gaps and dates. Use a 25-hour trailing mean contrast across 30 km, and test 20 and 40 km as distance sensitivities. Integrate a pressure-driven half-shear with bed dissipation and vertical mixing. Use Chezy 50, effective sampled depth from the bin geometry, density slope 0.00075/1500 per µS/cm. Include no pressure, mean-only and zero-inertia controls. Use the same mechanics in each case. No coefficient fitted to flow. New York is unpaired unless a gradient at the same time and place can be sourced.

## Measured

Keep the first two weeks separate from the second two weeks. Require 80% of full paired coverage per fortnight. Report mean half-layer errors, direction-specific reversal timing and missing matches and sign of low-water shear, include both seasons and gaps. A usable hypothesis must improve against mean-only and zero-pressure controls on second-half velocity, ebb and flood with no losses greater than 5% at other measured sites. Keep all exclusions and failed controls.

## Results

Over nine usable second fortnights mean profile error was 0.07868 m/s when both layers followed the observed mean. Bed drag and mixing alone gave 0.05548. Adding the 30 km pressure gradient gave 0.05337. Using 20 and 40 km gave 0.05242 and 0.05387 respectively. Instantaneous equilibrium gave 0.05495.

On the common layer turns, average flood timing error went from 10.81 minutes for the mean to 8.31 with pressure. Ebb error rose from 4.70 to 5.17. There were 486 common flood and 484 common ebb turns. With pressure all 486 of each direction had matches. The equilibrium calculation gave 8.92 and 4.06 minutes.

For observed mean speed under 0.05 m/s, the measured lower layer moved inland relative to the mean by 0.04782 m/s on average. The pressure model gave only 0.00795. The first fortnight also showed a deficit, 0.00668 versus 0.03958.

## Physics

The contrast supplies the right sign of force. Its strength depends on how rapidly the upper and lower water exchange momentum. The sampled thickness can be less than the total depth.

## Prediction

Layer errors improve against an observed mean copied to both depths. Ebb timing still fails the joint test. This is a reconstruction with a measured mean, so it cannot demonstrate advance forecast skill.

## Decision

Test whether mixing should weaken when dense water lies beneath fresher water. Keep the nominal distance fixed for that test.

## Limitations

Three USGS site-months had inadequate bin coverage. The New York station has no matched gradient in this archive. Each score averages site-month errors equally. No model competition is implied.

The mean current is observed, so this is a diagnostic of unresolved layer response, never an issued forecast. There is no colocated vertical salinity in this test. An estuary-wide gradient is a proxy for the local pressure field. Use the earlier gauge and survey records without changes to clocks or censoring on model error. No held-out salinity evaluation or local calibration.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-head-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/layer-motion-head-20261229.json)
