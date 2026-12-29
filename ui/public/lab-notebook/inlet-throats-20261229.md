# Does water lose energy when it leaves a surveyed constriction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-throats-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

An additional energy loss at narrow openings changed the storm peak by only 0.02 m/s on the finer grid.

## Question

The delayed flat helped the interior tidal levels but the storm maximum moved to a 20 m wide face near the closed barrier. Can an expansion loss at every locally narrow throat improve speed consistency without harming levels?

## Method

Use both meshes, the archived 300 s steps and the same gate, tide periods and observation support as the preceding lag experiment. Retain the finite flat filling time unchanged as the parent, with both original and delayed controls visible. Do not fit a particular opening, reach, grid or event.

Estimate the nominal receiving section on either side of every mobile face as the measured deep-cell volume divided by grid spacing. Only treat a throat narrower in section than both neighbours as a possible abrupt expansion. For the smaller neighbouring section B exceeding the measured face area A set K = (1 − A/B)². Set K = 0 elsewhere. This conservative symmetric adaptation of the Borda–Carnot loss applies no contraction coefficient and adds no separate barrier loss.

Recover the unmodified harmonic pressure solution on the 3 m cutoff grid and check reproduction of the original bed resistance. Let U be the amplitude of the face-normal velocity in this solution. Linearize K |u|u / (2 Δx) over one sinusoid using the energy-equivalent coefficient (8 / 3π) K U / (2 Δx). Add that nonnegative rate to the original damping. This isolates an unresolved pressure loss at mobile faces, without changing storage or moving water to a different owner.

## Measured

Verify the added term vanishes for equal sections and for a monotone taper. Check its sinusoidal mean dissipation, the harmonic power and mass budget, nonnegative cumulative friction and unchanged mobile sections. Report fraction of faces affected and separate baseline bed loss from the added loss estimate. Inspect the largest previous storm face and the new maximum at both spacings.

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

Also require no loss of over 1 cm at any comparison station relative to the delayed parent. Any convergence problem, unsupported station or adverse guard remains a failure. A clean result supports further verification on a frozen independent interval, never an immediate operational change.

## Results

The hypothetical expansion loss touched 9.8% of the 100 m faces. Its control bed resistance reproduced the earlier coefficients exactly, and the independent mean power check agreed to rounding.

Storm peaks were 2.76 and 3.92 m/s at 200 and 100 m. The 41.9% difference exceeded the 20% allowance. Mean RMS was 8.99 cm for ordinary tides and 31.56 cm for Pia at 100 m.

## Physics

The added nonnegative resistance was too small to explain the concentrated flow. An ideal sudden enlargement is also a weak description for some natural channels.

## Prediction

Nearly unchanged station scores supplied no independent reason to alter bed or entrance coefficients.

## Decision

Reject the standalone extra resistance. Keep all original deep-face coefficients for the overflow test.

## Limitations

The sudden expansion analogy comes from a steady-flow energy balance. The static harmonic approximation cannot represent every turbulent burst during a transient gate closure. A low speed can also be produced by excessive damping. Time-dependent stage data are available, direct velocity confirmation is absent.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the standalone extra resistance. Keep all original deep-face coefficients for the overflow test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-throats-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-throats-20261229.json)
