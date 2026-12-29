# Will two independent tide clocks improve current and conductivity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-clocks-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Two tidal clocks beat the plain seven frequencies on all six supported current series. The astronomical stress calculation alone remained stronger for two weeks.

## Question

Can the equally weighted pair of distorted tide forecasts improve the lower and upper currents, their reversals and the strength of vertical salt separation in Suisun Bay?

## Method

Freeze the earlier acoustic support, masks, UTC issue calendar and data hashes. Use only the first 14 days to learn each local response. Estimate diurnal and semidiurnal products and signed quadratic stress from the fitted current. Form two clocks using geocentric lunar and solar forcing, and seven fixed frequencies respectively. Average the resulting predictions with equal weights, following the earlier wake experiment. Include both components individually, the original seven-frequency fit, persistence, prelaunch mean and previous hybrid forecasts. Check earlier current and salt values to numerical precision.

Test both current halves, their mean and half-difference, timing of ebb and flood, false opposing flows and actual observed detections. Measure specific conductance separately at the lower and available upper sensors and on the exact paired difference. Forecast absolute upper and lower readings separately. Keep difference predictions signed. Do not score a missing upper at Van Sickle.

Require 80% training and verification coverage of each target to contribute to its group. Flag short or stale inputs and distinguish the fully supported Bay Point records. Generate the complete issue under a guard against reading the target archive and hash outputs before joining observations.

## Measured

Report paired 14-day, first five days, second week, final day and daily RMS plus target counts. Compare to both simpler and strongest prior methods. Reject a general replacement on any qualifying site regression. Include comparisons on identical turns with missing turns counted separately.

## Results

The mean of six 14-day current errors fell from 20.84 to 12.79 cm/s. Astronomy alone gave 11.94 and the prior phase and background combination gave 11.60. The clocks won twice against astronomy. Their first five days averaged 9.48 versus 11.63, then week two averaged 14.21 versus 11.95.

Only 27 of 227 opposing-flow samples were detected with 59 false calls. Against the plain fit there were 282 common flood and 306 common ebb reversals with mean timing errors of 16.21 and 15.99 minutes. The prior combined estimate detected 50 of the same 227 samples.

At six lower probes the clocks averaged 2,646 µS/cm versus 2,569 for astronomy. At four paired probes the signed separation error was 1,499 versus 1,219 with the previous direct shift. An early import conflict is preserved in the first source seal.

## Physics

An equal blend can cancel short-term phase error. It cannot create the river or storage change missing from both fits.

## Prediction

The first five days and the second week favor different current estimates. Opposing flows are particularly poorly recovered.

## Decision

Keep the original control. Test whether weakly separated frequencies or vertical shear explain the loss.

## Limitations

These seven station issues are development replays. Conductivity indicates salinity and does not uniquely determine a density field. An acoustic half mean is a point profile measure. No new issued forecasts or external benchmarks are implied.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the original control. Test whether weakly separated frequencies or vertical shear explain the loss.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-clocks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-clocks-20261229.json)
