# Can a resolved salt profile drive the simpler momentum rule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-hybrid-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A simulated salt profile could drive the simplified momentum rule and improve all three Bay Point months.

## Question

A twelve-layer salinity profile captures substantially more of the measured contrast, while the original signed momentum rule gives better velocities. Can they exchange only the information each needs?

## Method

Use the archived bed profile solver with twelve and twenty-four vertical cells at the median pressure height. For each following momentum interval supply the simulated concentration difference between lower and upper half means, with no observed salt difference. Keep the signed one-step momentum stress, testing the recorded sampled thickness and the median pressure depth. Compare both concentration diffusivities, each at 60-second intervals with a log-law bed. Include current, previous-only and opposite sign controls.

Report simulated 4–30 ft difference at CM24, separate from the lower-minus-upper half average used in the momentum equation. For CM31 and Toland use the half averages for transfer. In addition to the direct previous-state check compare the unstratified solver and an independent, fully coupled extension that restricts momentum viscosity only on vertical faces where the previous velocity difference times the local horizontal gradient is positive. Retain ordinary viscosity elsewhere. Do not tune to reversal labels.

Require exact column conservation and inversion under reversed signs. Compare mean concentration and RMS error, sampled velocities, both tide directions, false and missed opposing samples by fortnight at every campaign. Keep partial Toland results separate.

## Measured

Require a joint gain against the original two-layer coupled calculation in each supported CM24 second half, no loss of crossings, and credible transfer before recommending further testing. Growth at CM31 remains unsupported by a vertical reference even when the velocity error improves.

## Results

With the preceding simulated vertical half difference, the 12-cell profile and pressure-depth momentum gave 5.04 cm/s and 2,262 µS/cm errors. Flood and ebb errors fell to 7.28 and 5.47 minutes. Forty opposing intervals were correct, two false.

Using a signed viscosity switch on each face instead gave 5.84 cm/s and 2,582 µS/cm. The one-way transfer worsened Van Sickle summer flood timing to 8.10 minutes from 7.17.

## Physics

The profile can supply useful information, but the one-way version moved salt with different velocities from those reported for the channel.

## Prediction

Better local diagnostics do not show that sharing the same transport will work.

## Decision

Require a two-way correction with the same half-volume fluxes before further consideration.

## Limitations

A one-way embedded profile is a diagnostic, since the corrected velocity does not drive its salt. Testing the coupled variant prevents mistaking such information transfer for a self-contained solver.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Require a two-way correction with the same half-volume fluxes before further consideration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-hybrid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-hybrid-20261229.json)
