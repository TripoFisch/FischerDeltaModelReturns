# Does a moving gate add predictive value beyond one velocity head?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-torque-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A fitted plate model improved the combined error but lost its advantage at higher water and missed the opening angles.

## Question

Does a gate loading estimate explain the Calcasieu losses once a simple kinetic-energy control and one system coefficient are included?

## Method

The earlier fit carried most of the A3W loading to a deliberately light, much larger gate. Using the independently reported minimum submerged opening head to indicate loading lowered the error sharply. The measured head is across the complete installation and can be smaller than one barrel velocity head. This follow-up tests the explanation, after seeing the prior errors. It cannot claim fresh evidence.

At measured discharge compute e = (Q/A)²/(2g). Use h = e as a no-gate reference and keep the measured-opening series law. Try (1) h = e plus the measured, fully submerged opening head, (2) a passive hinge whose effective curtain area is A sin θ, equating submerged load L sin θ to the force of the deflected jet 2e cos θ/sin² θ, and (3) a full-area inclined plate 2e cos² θ = L sin θ. Use the fully submerged opening head as a rough L, and separately the weight reconstructed at maximum depth as a mechanism diagnostic. In the latter two cases take the streamwise component of the resisting force L sin θ cos θ as a pressure loss. Do not infer gate work from a static moment. Measure angle errors against figure 5, retaining both reports as an alternative on inconsistent points.

Also let the conduit contribute a nonnegative multiple of e. Fit this one coefficient by squared head residual at one water level on no-insert observations only. Test it on the other level, then swap. Apply it unchanged to buoyancy variants at the same held-out water level. Include a no-hinge fit, the measured opening model and each mechanism on equal footing. Strictly exclude target heads when fitting. Include a comparison against θ-independent opening loss and the opening scale without a high-head loss term.

## Measured

Keep the direct data uncertainties, time-independent hydraulic support, signed bias and single deletion tests. Require 5% lower head RMSE against both untrained h = e and the matched fitted no-hinge control on each head setting at no inserts, stability to deletion and no insert-case deterioration. A predicted-angle mechanism also needs lower angular error than a constant 45° reference. All results remain research on system losses.

## Results

Without inserts, one velocity head gave 0.0184 ft RMS error across both settings. The transferred equation using observed opening pressure gave 0.0195 ft.

The fitted plate with reconstructed weight gave 0.0146 ft overall. At higher water it missed by 0.0140 ft versus 0.0058 ft for the simple kinetic estimate.

The same plate missed the higher-water angle by 17.4° against 14.3° for a constant 45°. A curtain-like opening cut that angle error to 4.4° but also failed the full loss test.

## Physics

The aperture and load affect angle and energy in different ways. A pressure-loss fit alone does not establish that gate motion is right.

## Prediction

No candidate passed both water settings, the deletion checks and the inserted buoyancy conditions. This was exploratory on the same small data set.

## Decision

Keep the simple kinetic baseline as a required comparison. Reject replacement of the production gate equation.

## Limitations

Opening head is a small-pressure estimate near closure, not the effective submerged weight or its moment arm. The angle and loss plots share the same runs. A model that ignores the opening and closing history cannot establish closure, particularly for four inserts.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the simple kinetic baseline as a required comparison. Reject replacement of the production gate equation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-torque-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/calcasieu-torque-20261229.json)
