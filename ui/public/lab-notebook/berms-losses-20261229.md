# Can a passive series of losses explain the Alviso discharge without a limiting coefficient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-losses-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Adding the resistance terms gave 6.40 ft³/s RMS error per pipe when entire pressure ranges were left out.

## Question

Is the first hinge result reproducible when energy losses add in series, or when a physical opening threshold replaces the smooth hinge?

## Method

The earlier combined hinge and drag estimate reduced head-held-out single-pipe error from 13.17 to 7.00 ft³/s but required a coefficient at its upper bound. The 27 survey points are now development data. Repeat the exact head bands, held groups, perturbations and high versus low divisions. Give no credit for a free coefficient exceeding one.

Compare three distinct two-scale responses on the full area. The first uses additive head losses. Divide the ideal discharge by the square root of 1 + (loading / head)² + head / drag scale, combining the small-opening loss and large-head resistance in series. Second, let the gate stay closed until an opening head is exceeded, then use only the excess head in the square-root law and its drag term. Third, combine the pressure-dependent hinge and saturation as in the first study but fix the ideal leading amplitude to unity. This is a nested diagnostic. No free intercept or independent constant losses in any variant.

Fit by least squares in discharge over the original 121 × 121 logarithmic grid of positive depth scales from 0.01 to 10 ft. Test three inches of air gap at the inlet as a separate generalization check. Keep one-way behavior, nondecreasing discharge, ideal-flow bound and positive energy losses through the measured range. Apply the same fit to identical head groups in each panel. Document blocked support, underdetermined thresholds and boundary estimates.

## Measured

Require 5% lower held-head RMSE than the calibrated constant through both regimes and overall, gains on the shifted and wider head groups, no scale reaching a bound in any main test and improvement under the original single-point and marker sensitivities. Require no reversal in the near-full check. A useful replacement for the previous combined shape also needs a 5% whole-period gain against that shape on both full and near-full tests and no regime deterioration on either. A measured rating at an independent structure is needed before use.

## Results

The same comparisons gave 13.17 ft³/s for a trained constant and 7.00 ft³/s for the earlier product response. The additive loss model reduced the errors by about 51% and 8.6% respectively.

The result held across wider and shifted blocks, single omissions and marker checks. Assuming three inches unfilled gave 6.37 ft³/s. A hard opening threshold and the fixed-amplitude product failed the full comparison.

The agency equation gave about 5.06 ft³/s on the survey used to fit it. A separate physical-model transfer subsequently rejected scaling by height alone.

## Physics

Adding energy losses is compatible with passive flow and removes the amplitude ambiguity. This does not identify the mechanism uniquely.

## Prediction

Within-site conditional evidence only. No supported model-wide gain or independent operational validation.

## Decision

Retain additive losses as a research equation at related devices. No default change.

## Limitations

This is a measurement-conditional structure test. The survey was used to calibrate PONDCALC and informs these choices. It cannot be an independent field validation or determine how many gates are open today.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain additive losses as a research equation at related devices. No default change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-losses-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-losses-20261229.json)
