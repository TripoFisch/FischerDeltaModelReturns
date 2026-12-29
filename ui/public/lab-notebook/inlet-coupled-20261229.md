# Do shallow crossings and finite filling time need each other?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-coupled-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Only one combination passed all four development panels. It let flooded shallows share water while keeping the original delayed filling time.

## Question

Rapid communication through mapped saddles helped the storm while finite filling helped ordinary tides. Can both mechanisms share one conservative water budget?

## Method

Run the two registered upper-level mechanisms together on the unchanged 3 m active mask and the original clocks. Reuse every supported saddle, 20 m routing, pressure law, dry-limit repair and nonlinear tolerance from the wet crossing calculation. Reuse the complete delayed storage law and its initialization from the lag trial. Apply each hypothesis to every cell. No inclusion or tuning based on where a maximum occurred.

First use the original lag time derived only from permanent deep openings. This treats the cross-saddle flow as a transfer between owner stages and assumes the distributed store still fills from deep water. Then recompute the response time from the same passive plan area divided by the sum of deep opening capacity and the measured shallow-flow rate derivative at mean water. Use the identical derivative already preconditioning the nonlinear solve. Keep the first trial visible even if it fails. Neither introduces a multiplier.

Advance the passive water as a monotone local relaxation within each global pressure solve, conserving across the active network, surveyed transfers and external gates. Independently check agreement with the old response when lateral capacity is excluded, no longer filling time under the second capacity, exact uniform stages on the measured table, positive mobile storage, nonnegative transfer losses, finite gate pressure and original volume checks. Keep the aggregate surface and opening definition unchanged.

## Measured

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

Retain every parent table. Also require no greater RMS error on any of the four paired stage panels than the instantaneous overspill parent, and no more than a one-centimetre increase at any gauge relative to the finite filling parent on either quality subset. Include numerical failures. A promising correction is still subject to time-step and independent field validation.

## Results

At 100 m, the ordinary peak fell from 10.08 to 1.82 m/s and the storm peak from 9.78 to 2.98 m/s. The two resolutions now agreed within 4% on ordinary peaks and 14% in Pia. Net storage errors passed the existing threshold.

Ordinary mean RMS fell from 10.43 to 9.01 cm. The storm mean rose slightly from 31.49 to 31.60 cm. Marollegat’s largest simulated storm high remained 26 h 50 min earlier than the measured maximum.

Adding mean-water overflow conductance into the filling time reduced the maximum delay to 10.59 minutes. Mean RMS then rose to 11.55 cm in the finer ordinary trial and failed the registered parent checks.

## Physics

Mapped discharge and passive filling can obey the same signed water balance. Peak mobile speeds now vary less with grid spacing. No current observations establish the true velocities along the shallow paths.

## Prediction

Ordinary heights improved, while storm height and timing still need work. The observed exterior water level is a driver throughout.

## Decision

Freeze the first combination for the October transfer and shorter-step storm replay. Reject the faster response. Keep every operational model unchanged.

## Limitations

A crossing uses the permanent owner’s water level, while the attached storage can respond later. This representation omits propagation within the flat. A numerical pass cannot establish that routing and local currents are correct.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Freeze the first combination for the October transfer and shorter-step storm replay. Reject the faster response. Keep every operational model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-coupled-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-coupled-20261229.json)
