# Can Sturgeon carry a coastal tide over its own Bay delivery mesh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-tidal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A common rotating tide improved water levels over the earlier survey. The local tide and current estimates remained stronger.

## Question

How much of the water-level and current error follows the choice of computational shoreline and the boundary cut?

## Method

Build the native coarsened NOAA mesh under the existing Bay region settings. Keep its open-sea and Delta classifications. Use the package’s wet triangle gradients, positive-depth prism and transverse areas. Store surface displacement at nodes. Use one signed two-dimensional velocity per triangle. Treat triangles with two wet vertices as along-edge motion without Coriolis, as no transverse pressure difference can be resolved. Exclude storage in entirely unsupported slivers and report it explicitly. Check for disconnected wet patches and deny a forced crossing or target without a valid sea path.

Use the linearized depth-integrated pressure and continuity equations. Adopt the previous 0.020 Manning parameter, 0.5 m/s reference speed, 38 degrees north and gravity of 9.80665 m/s². For the main run impose a uniform outer elevation and an outgoing long-wave condition at the Delta cut. Use a pressure gradient linear in triangle coordinates and the adjoint divergence with the same wet volumes. Count work at the prescribed nodes, not at an arbitrary section. Repeat at zero rotation and reversed rotation. Add a blocked eastern end and 0.25 and 1.0 m/s reference speeds as stress tests. The triangular pressure solve is new. The wet geometry and potential-flow control come from the actual adapter.

The rotating, 0.5 m/s, outgoing, uniform entrance treatment on the actual repaired mesh is primary. Compare the original unmodified 600 m and 300 m survey, no repair on this mesh as a sensitivity when connected, and forcing geometry independently. Use the same station definitions and reject unsupported probes. The eastern boundary is farther east than the previous survey, so report the combined change and avoid attributing the difference solely to triangle shapes.

Normalize each harmonic by the simulated complex elevation at San Francisco and force it from the prefit annual San Francisco coefficients only. Never use a target reading in the pressure field. For the historical 09 UTC level trials reuse the exact measured clocks and issue eligibility rules from the Bay prism study, every three days beginning 2 April 2023 or 2024 plus 14 nonoverlapping dates in 2021. The atmospheric state and sea-level background are absent from this wave test. The empirical 72-hour offset is a separate station readout.

The tide at San Francisco provides forcing from a precomputed annual fit. Exclude both it and Point Reyes from every Bay level result. Use measured hours at Alameda, Richmond, Redwood City, Martinez and Port Chicago on the prior 09 UTC issue calendars, plus separate inland and stricter position checks. Reconstruct 336 hourly targets starting one hour after each launch. Take each model’s own mean stage error over the preceding 72 hours through an hour before launch as a separate offset, then repeat through five hours before launch. Require 85 percent valid history over 59 days, 20 of 25 recent hours and 58 of 72 hours in the offset. Require 90 percent common native measurements per forecast band and at least four launches. Repeat the earlier simultaneous-clock, all-finite and disjoint-date checks. Keep the 15-term, 56-term and unadjusted published tide, held reading and uniform San Francisco tide comparisons on the same support.

Use only direct velocity from the shared water calculation, projected from the matched patch into true east and north. Repeat all usable cases on the existing NOAA s06010 bin 16, s08010, s09010 and s10010 bins 4 and 2. Match the original minute in every UTC hour. Apply the same exact 09 UTC start grid every three days in 2023 and 2024, deployment and depth flags and the published current predictions only on the same bins and clocks. Compare the direct physical velocities, held reading, 35-day and mixed meter predictors. Recompute prior controls only if the archive cannot supply their exact values. No 2021 meter comparison.

Require 70 percent matched hours per forecast band and at least four forecasts per bin. Preserve each bin and vertical-support check. Repeat with a five-hour input delay for the historical meter controls and every fifth issue if support permits. Check vector RMS and wrong direction when the observed speed along the flood bearing exceeds 10 cm/s. Record every supported bin and all five lead bands used for the tidal heights.

## Measured

Measure per-site bias, RMS, centered RMS, range and equal-site mean RMS on the full 336 h, hours 1–48, hours 49–168, week two and day 14. Retain every failure and state support by year. A useful physics gain requires at least one percent reduction against the previous rotating physical calculation in whole and week-two mean RMS in 2023, 2024 and 2021, no average increase over the first 48 hours or day 14, no site-band increase over five percent and no loss on delayed, disjoint or all-finite panels. A predictive gain requires those same checks against the independent per-site annual fits. Keep numerical, physical and forecasting conclusions separate. Report the matched published harmonic as an additional reference without claiming issued-model superiority.

For the stated primary require whole and week-two vector RMS at least one percent lower at every supported bin, no increase in first-48-hour or day-14 error, no overall increase in wrong-direction rate, numerical admissibility and no reversal on delayed or separated checks. Apply independently against the previous rotating solution and the mixed point predictor. Never substitute a neighboring bin or a section discharge for an acoustic reading. No local regression can change the conserved model.

Require positive water support and numerical pass before field evaluation. Maintain a separate aggregate gain relative to the older rotating 600 m survey and relative to local astronomical fits. Apply the original five-site rules in every year, including 300 m as a mesh control. Include a strict native triangle subset alongside any prior position filters, and report if it shrinks. A transfer with missing point support cannot be a Bay-wide success. Treat nonconvergent or anomalously energetic methods as unsupported.

## Results

Average fourteen-day gauge RMS changed from 18.66 to 17.00 cm in 2021, 16.99 to 15.54 cm in 2023 and 17.07 to 15.63 cm in 2024. In 2024 the local fit scored 7.23 cm and the published harmonic 8.23 cm.

Rotation mattered. Removing it produced 16.43 cm in 2024 and reversing it 17.16 cm. Stronger uniform drag gave 12.80 cm but failed the complete test. Closing the east raised the error to 29.20 cm.

Six of ten eligible meter panels passed against the earlier physical control and none against the local mixed predictor. Four 2023 panels were unsupported. At Southampton bin 4 in 2024, vector RMS improved from 23.57 to 19.18 cm/s but wrong directions rose from 786 to 882.

## Physics

These pressure and velocity responses are physically consistent on fixed support. A depth-mean velocity does not specify the flow at each meter depth. Small shoreline ambiguities persist.

## Prediction

The physical comparison passed for levels at both earlier fixed-drag scales across the registered calendars. No complete current gain or issued-model superiority is established.

## Decision

Keep this as a numerical comparator. Test local drag and exact shore constraints before any operational decision.

## Limitations

Historical replays can include post-issue observation corrections. Do not infer real-time issuance or public-model superiority. The acoustic meter sees a depth bin while the hydraulic model returns a patch-mean velocity. A match at one point does not validate section transport.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep this as a numerical comparator. Test local drag and exact shore constraints before any operational decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-tidal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bayfvcom-tidal-20261229.json)
