# Can tidal straining build the observed salt difference without feeding it back?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-column-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The inherited mixing rate removes the salt difference much faster than tidal straining rebuilds it.

## Question

Can the measured horizontal gradient and mean velocity alone create the vertical salt needed by the signed mixing rule?

## Method

Integrate a two-layer local column with zero initial salt difference. Prescribe the instantaneous lower conductance gradient between adjacent gauges, the same mean velocity and depth support as bed-density. Never feed the upper sensor or the measured shear to the internal salt model. Positive velocity is inland. Fit nothing.

Use the published pressure and quadratic bed drag. Compare no vertical difference, direct measured difference for reference only, and a prognostic difference driven by twice simulated half-shear times gradient. Restore static stability by overturning. Test the ordinary scalar relaxation at 8 u*/(15 H) from the earlier transport study, the same rate as signed momentum with lagged stirring, and no diffusive loss as an upper persistence limit. Pair any local anomaly source with an equal and opposite upper change. Test signed reversal of both forcing terms, homogeneous conditions and salt conservation of vertical exchange.

Use the same documented two-height station masks and 25-hour regional-reference coverage as the earlier signed trial. Retain a separate current-only comparison at CM31. Require at least 80% in each fortnight for the primary comparison. Retain partial rows. Score weeks 1–2 separately from 3–4.

## Measured

Report velocity and vertical salt RMS, mean jump, flood and ebb time error with common turns and missed predictions, and coincident opposing samples. Require improved RMS for both quantities with no material timing loss in either direction. Retain a failure if a mechanism helps speed but hurts chemistry. No forecast claim.

## Results

Across three Bay Point second halves the inherited rule produced only 7.56 µS/cm of mean difference. Coupling mixing to momentum yielded 7.85. Observed means were 2,096–2,887 µS/cm.

Coupled velocity error was 5.70 cm/s. Directly supplying the measured difference recovered 5.04, reproducing the earlier result. Suppressing all mixing gave 5.46 but generated a 22,419 µS/cm simulated difference at CM31 in August 2022.

Uniform water, zero current, reversed orientation and signed pressure checks passed.

## Physics

A stable layer cannot affect momentum if the scalar calculation erases it. Zero diffusion also permits unrealistic accumulation.

## Prediction

The measured control is diagnostic only. The internally calculated jump misses almost all the observed contrast.

## Decision

Keep the two-layer coupled equation as a control. Test alternative geometry, gradient and scalar transport.

## Limitations

The mean is measured. A local vertical moment is conservative around that mean but cannot establish whole-reach salt routing. The lower horizontal gradient includes the lower target instrument.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The first script stopped during import before scoring. The second hash list retains the corrected import order.
- 2026-12-29 · Keep the two-layer coupled equation as a control. Test alternative geometry, gradient and scalar transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-column-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-column-20261229.json)
