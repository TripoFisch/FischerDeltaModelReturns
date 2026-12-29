# Does a tide arriving at launch invalidate a full-cycle level correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-transition-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Estimating the level at launch overcame the five-day Collinsville miss but worsened the earlier October launch.

## Question

A 25-hour shift at Collinsville was −1,513 µS/cm while the first day was too fresh. Can a changing salt front be recognized from launch conditions without a site-specific rule?

## Method

The October 18 model was closer over five days before assigning a level adjustment. The added astronomical products improved all six station groups on development cases. Freeze those products for this separate test before reading transfer outcomes. Recompute every registered trial only on the three original development windows.

First estimate how much of the closing residual survives extrapolation by the earlier derivative, using the last two complete 25-hour means and a least-squares slope fitted to all seven days with the daily and twice-daily astronomical tide. Apply the sign-agreed extrapolation across one 25-hour midpoint separation, limit it to the original innovation and retain the earlier decay. Compare either derivative alone and a conservative agreement test.

Second, fit both earlier and simulated tides including their products. Use these to compare the two slow components at the common instant of launch, remove the initial level only if this and the observed closing shift disagree, and cap any reduction to preserve the sign. Test daily versus weekly estimates. As a separate nonlinear alternative, constrain only the portion of the first simulated daily range that lies outside the previous observed range. Where the simulation is completely enclosed, no prior correction is forced. Test this method on both the whole network and just the sites between a saltier and fresher meter.

Run two contrasting cases when those fail. One weights the correction by how similarly the two local amplitude and phase signatures evolve in the prior and simulated periods. The other treats the boundary of the estuary differently from a grade change at an interior branch and bases the relaxation time on the shorter path instead of the sum. Preserve all adverse results.

## Measured

A candidate must improve October 18 over five days, maintain the other two five-day dates, remain useful on all supported stations and avoid hidden late losses. Compare scores with DSM2 and held readings without using them for site-specific tuning. No new calendar or post-transfer selection.

## Results

At Collinsville on October 18 a fit to the last and first 25-hour residuals suggested a −376 µS/cm correction instead of −1,513. The five-day error fell from 1,410 to 1,216, below 1,242 for the earlier QUAL reconstruction. On October 3 the same method raised error from 1,348 to 1,486.

The short fit won all 21 paired five-day comparisons yet produced 40 wider losses greater than 5% relative to the previous study. The 14-day regional error was 337, above 335 for the simpler nonlinear products, and 18 cases worsened by more than 5%.

Only correcting the portion of the simulated range outside earlier measurements gave 378 on the full window. Using the shorter of the two travel times gave 345. The past-day derivative alone gave 335 but still missed Collinsville over five days.

## Physics

A mean difference between consecutive tidal cycles can overcorrect a changing local level. Extrapolating a short trend is also unstable.

## Prediction

No universal shift met the registered criteria. October 18 had opposite trend signs over the preceding 25 hours and the preceding week.

## Decision

Check a direction-change rule on the same development windows. Keep the prior tide-only alternative as the simpler control.

## Limitations

Adjacent windows are seasonal development cases. One or two readings at the end of a tide cannot establish a density change. A model-driven range or slope is available only if the full simulated output is available.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Check a direction-change rule on the same development windows. Keep the prior tide-only alternative as the simpler control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-transition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-transition-20261229.json)
