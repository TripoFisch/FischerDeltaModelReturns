# Can a conservative shear response predict the two layer reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-exchange-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

Given the observed mean current at Roe, a local residual exchange cut the next fortnight’s two-layer velocity error from 0.0819 to 0.0428 m/s. It did not transfer consistently to other sites.

## Question

Does a delayed two-layer response recover measured opposed currents and the timing of both reversals on other dates and in other channels?

## Method

Use equal halves of the sampled vertical profile with a measured depth mean as the only time-varying driver. The upper and lower velocity corrections must exactly cancel when combined. Compare equal velocities, a fixed historical M2 lead of twenty minutes split symmetrically around the mean via a local derivative, a shared velocity and acceleration response, and the same response with a constant residual exchange. A higher-risk alternative adds a bounded memory of recent speed and flow direction to model different mixing after high speeds.

Fit shared terms only in the first fourteen days at Roe Island using the two half-profile observations. Keep the full following fortnight, Carquinez Strait, Middle Point and the Hudson separate from fitting. Use only current and preceding samples of the measured mean for the response. Discard any interval lacking the required history from all compared methods. Score half-profile velocity and opposed-direction frequency, and compare reversal timing under common event support. Count missing crossings.

## Measured

Require exact volume-weighted cancellation to 10⁻¹² m/s, no estimated velocity from a missing input, smaller layer RMS error and smaller paired reversal timing error for each direction, with at least 90% of baseline paired events and no worse missed-reversal rate on each transfer site. Record failures and unsupported events. No operational promotion is possible with an observed mean driver.

## Results

At Roe, the first fortnight fit changed the following fortnight’s flood timing error from 16.18 to 6.39 minutes and ebb error from 6.63 to 2.06 minutes with no additional missing turns. The speed-history variant gave 0.0402 m/s, 5.01 minutes and 4.33 minutes.

A fixed 20-minute harmonic lead worsened velocity error to 0.0918 m/s and ebb error to 16.16 minutes. It lost two flood pairs. A response based on speed and acceleration improved velocity but made ebb timing worse.

Transferring the Roe residual to the second Carquinez fortnight worsened ebb error from 2.57 to 4.24 minutes. On the second Hudson fortnight ebb error rose from 8.25 to 13.92 minutes. No shared law passed all sites.

## Physics

Both layers recombine to the observed sampled-column mean by construction. A fitted residual could include density gradients, lateral asymmetry and unresolved instrument effects.

## Prediction

Only the shear was reconstructed. All arms used a contemporaneous measured mean current. No real-time availability or full tide forecast skill was demonstrated.

## Decision

Do not export a fixed exchange offset across sites. Challenge it with independently measured layers, local calibration and a nonlinear bed balance.

## Limitations

The observed column mean contains the same instrument readings as its component layers. This is a conditional hindcast of shear only. The mixing coefficients cannot be read as universal friction constants.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not export a fixed exchange offset across sites. Challenge it with independently measured layers, local calibration and a nonlinear bed balance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-exchange-20261229.json)
