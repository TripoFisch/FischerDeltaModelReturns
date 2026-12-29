# Can a resolved salt profile drive the simpler momentum rule?

A twelve-layer salinity profile captures substantially more of the measured contrast, while the original signed momentum rule gives better velocities. Can they exchange only the information each needs?

## Design

Use the archived bed profile solver with twelve and twenty-four vertical cells at the median pressure height. For each following momentum interval supply the simulated concentration difference between lower and upper half means, with no observed salt difference. Keep the signed one-step momentum stress, testing the recorded sampled thickness and the median pressure depth. Compare both concentration diffusivities, each at 60-second intervals with a log-law bed. Include current, previous-only and opposite sign controls.

Report simulated 4–30 ft difference at CM24, separate from the lower-minus-upper half average used in the momentum equation. For CM31 and Toland use the half averages for transfer. In addition to the direct previous-state check compare the unstratified solver and an independent, fully coupled extension that restricts momentum viscosity only on vertical faces where the previous velocity difference times the local horizontal gradient is positive. Retain ordinary viscosity elsewhere. Do not tune to reversal labels.

Require exact column conservation and inversion under reversed signs. Compare mean concentration and RMS error, sampled velocities, both tide directions, false and missed opposing samples by fortnight at every campaign. Keep partial Toland results separate.

## Evidence and decision

Require a joint gain against the original two-layer coupled calculation in each supported CM24 second half, no loss of crossings, and credible transfer before recommending further testing. Growth at CM31 remains unsupported by a vertical reference even when the velocity error improves.

## Calendar and protection

Source 419b6536f7ec3e92729cb34c844d877c11405913. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests, forecast or deployment. These are known retrospective campaigns.

## Limits

A one-way embedded profile is a diagnostic, since the corrected velocity does not drive its salt. Testing the coupled variant prevents mistaking such information transfer for a self-contained solver.
