# Can we replay the whole tide on an actual two-dimensional survey?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-surface-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A linear model matched the three ordinary gauges to 5.78 cm with the effective opening but would put water below the bed.

## Question

How much of the single-harmonic improvement remains across all measured stages and through a barrier closure?

## Method

Use a depth-integrated time-marching solver on the same connected 2019 area as the frozen frequency-domain experiment. Use the computed vector drag linearization from the effective M2 test without any stage fit as a common interior resistance. Include sea-level response and storage at each cell, conserving every face flux. Force only the observed exterior. Compare the previously registered current, measured-geometry and historically effective gate laws with the same trigger and reopening logic as the native solver. Report each branch and measure sealed exchange.

Declare numerical method, opening law, boundary support and whether omitted flows permit scoring before running. Require independent conservation, a passive entrance, finite positive volume where hydraulics permit and a manufactured check on the pressure gradient. Run each development case on the 200 m mesh, halving the time step as in the native solver. Verify any proposed improvement on a 100 m grid too. A fixed-depth plane can store an impossible negative column on a flat. Quantify this directly, retain it as a mechanism case only when material, and test an alternative with finite-volume wetting. Distinguish a shared exterior control from branch-specific flows.

Use only the authorized development records. The primary comparisons are the fully forced 10 days 17 hours and 60 hours of Storm Pia, each using exact common ten-minute observations at Roompot Binnen, Stavenisse and Marollegat. The exterior Roompot level is the only measured input. Compare against the same component, the previous physical aperture at unchanged coefficient and copying the exterior to all sites. Repeat the original common-clock calendar as an initialization warning. Propagate unsupported coverage, raw and exact code 00 paired screens and any failures. No measurement-based adjustment of phase, level or magnitudes. Keep the external time series unmodified on the quality subset.

Compare station RMS error, signed and centered error, largest stage and its timing, M2 gain and phase, separate signs of exterior stage change, closure, and integrated volume checks. Require zero operational gate changes except the named tests. Compare at five minutes and halve the step for serious candidates. Use the same three stations throughout, no spin-up relief for storm, and score fixed closure intervals separately.

## Measured

Withhold any new operational selection. To consider one candidate on the fresh dates, require at least 90 percent paired data, at least 1 percent lower mean RMS on each fully supported development period, no more than 5 percent station regression and no mean loss to carrying the exterior. Retain those safeguards at half step and on the 00 panel. Keep the incomplete period visible. Require one closure during Pia, none during ordinary tides, less than 0.01 m³/s leakage when fully sealed, no adverse pressure work worse than 1 W and net storage drift below 0.1 percent of a representative tidal prism. Explain conflicts with the older incomplete comparison if present. Retain all weaknesses, and do not promote any correction on these cases alone.

Compare between meshes for any serious candidate. Require less than 2 cm change in average error and less than 5 cm change at every site. Any omitted material exchange, unaccounted dry storage or failed checks bar selection for the reserved dates. Lock the selection order before reviewing candidate outcomes.

## Results

At low water the fixed storage plane implied a deficit as large as 95.22 million m³ and a negative volume in at least one cell on 2,803 steps. Newly flooded area was also omitted, by up to 49.01 million m³.

At the surveyed aperture and existing coefficient the fixed plane gave 14.29 cm in ordinary tides and 33.46 cm during Pia. The direct effective-area treatment scored 39.08 cm during Pia.

The precise linear water balance measures consistency with a fixed storage operator, which permits an impossible physical state.

## Physics

Negative volume disqualifies these fixed-plane trajectories even when total algebraic storage closes.

## Prediction

Only the propagation mechanism is informative. The physically impossible trajectories were excluded from selection.

## Decision

Reject the linear plane as a hydraulic candidate. Retain it as a control for finite-volume wetting.

## Limitations

This is a separate research solver. A harmonic stage agreement cannot imply a successful storm hindcast, service readiness or an issued forecast.

These are measured-boundary hydrodynamic replays. Full real-time issue support and operational validation are separate questions. A 2019 survey and point gauges can differ in geometry, spatial support and surveyed period.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the linear plane as a hydraulic candidate. Retain it as a control for finite-volume wetting.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-surface-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-surface-20261229.json)
