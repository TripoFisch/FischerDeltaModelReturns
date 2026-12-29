# Can the Collinsville correction recover faster without losing the surrounding stations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-mechanism-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Tidal products reduced the average station error without a large loss on any of the 122 shared cases. Collinsville still missed its short test.

## Question

Can a shorter retention of an isolated level change and a flow-sensitive tidal waveform address different mechanisms on the development dates?

## Method

Compare two physically distinct alternatives, separately and in combination, on all three original development starts only. No code differences between stations. Use only the earlier week and the historical field. Freeze this question before opening the new transfer scores and keep the new targets outside all design decisions.

First remove the portion of the closing offset unsupported by the previous two complete cycles over one semidiurnal tide. Estimate the signed portion that survives the three-cycle tolerance check from the earlier work, then apply the original depth-dependent decay to that portion. Compare the transient with a control using just the earlier shared offset and a complementary response smoothing the unsupported part for a lunar day. Preserve the retained concentration signal at end members in a separate sensitivity.

Second add explicit tidal distortion using the measured daily and semidiurnal complex predictions at each site to form the overtide and compound products. Estimate observed and simulated local responses with simultaneous trend removal, and apply half the difference to the simulated trajectory in the same manner as the prior two-band correction. Test a null harmonic variant that retains only the strongest semidiurnal component. As a bold alternative account for a delayed tidal bank response with a filling and draining state that relaxes faster while filling. Construct its effect from fitted prelaunch oscillations and simulated trajectories. No observation after launch is used.

Evaluate all arms against the same frozen before and after errors, including Collinsville and the regional impact. Keep only cases with supported controls and fit fallback explicitly marked. Use the same 3%, one-sample observation sensitivity at Collinsville. No alternative is re-evaluated or selected on the three transfer targets.

## Measured

Require improvement in the previous October 18 Collinsville five-day error, compare the other two starts, last week and all paired cases, and require no regional deterioration. Publish losses and prelaunch failures. Do not promote any candidate without a separately authorized independent date.

## Results

Adding the daily times twice-daily product and the twice-daily square reduced the regional 14-day RMS from 343.04 to 335.1 µS/cm. Ninety-six estimates improved and none worsened by more than 5%. The seven-site average went from 584 to 564 with 21 of 21 wins against earlier QUAL. Outside the eight flagged stations the mean fell from 274 to 270.

Across the first five days error fell from 293 to 289. The October 18 Collinsville miss barely moved, from 1,410 to 1,406. Removing the level adjustment altogether gave 1,178 that day, beating 1,242 for QUAL, but raised the five-day regional error to 379.

A fast bank fill and slower release scored 363 over the fortnight and won only 17 of 21. Decaying unsupported level differences over one semidiurnal tide gave 359 with 32 large losses. Giving the adjustment a full lunar day gave 358 with 28 large losses.

## Physics

Nonlinear tidal distortion appears worth retaining as a hypothesis. A generic storage delay and a shorter relaxation did not address the same error.

## Prediction

Small but broad gains on known station starts. None of the new wave and storage variations used the other three dates.

## Decision

Keep the product tide as the conservative alternative for a future separate trial. Investigate the level at the instant of launch.

## Limitations

The estimated nonlinear response represents a local waveform or storage delay, not a fitted bank elevation or conservative mass balance. These are development tests on previously examined dates.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the product tide as the conservative alternative for a future separate trial. Investigate the level at the instant of launch.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-mechanism-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-mechanism-20261229.json)
