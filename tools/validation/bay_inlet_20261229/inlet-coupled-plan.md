# Do shallow crossings and finite filling time need each other?

Rapid communication through mapped saddles helped the storm while finite filling helped ordinary tides. Can both mechanisms share one conservative water budget?

## Design

Run the two registered upper-level mechanisms together on the unchanged 3 m active mask and the original clocks. Reuse every supported saddle, 20 m routing, pressure law, dry-limit repair and nonlinear tolerance from the wet crossing calculation. Reuse the complete delayed storage law and its initialization from the lag trial. Apply each hypothesis to every cell. No inclusion or tuning based on where a maximum occurred.

First use the original lag time derived only from permanent deep openings. This treats the cross-saddle flow as a transfer between owner stages and assumes the distributed store still fills from deep water. Then recompute the response time from the same passive plan area divided by the sum of deep opening capacity and the measured shallow-flow rate derivative at mean water. Use the identical derivative already preconditioning the nonlinear solve. Keep the first trial visible even if it fails. Neither introduces a multiplier.

Advance the passive water as a monotone local relaxation within each global pressure solve, conserving across the active network, surveyed transfers and external gates. Independently check agreement with the old response when lateral capacity is excluded, no longer filling time under the second capacity, exact uniform stages on the measured table, positive mobile storage, nonnegative transfer losses, finite gate pressure and original volume checks. Keep the aggregate surface and opening definition unchanged.

## Evidence and decision

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

Retain every parent table. Also require no greater RMS error on any of the four paired stage panels than the instantaneous overspill parent, and no more than a one-centimetre increase at any gauge relative to the finite filling parent on either quality subset. Include numerical failures. A promising correction is still subject to time-step and independent field validation.

## Calendar and protection

Use the 2019 Rijkswaterstaat bed, water-level source files and numerical methods already archived by the Dutch and Zeeland studies alongside Sturgeon 2.1.3. Use only their familiar continuous ordinary and Storm Pia development records. Their original interval with incomplete spin-up remains excluded. Never load the recent independent transfer records in tuning. Request no new observations. No 2025, C97 or other protected campaign. Keep original plans and outputs intact. No changes to production, deployment or public scoring. Run all numerical comparisons on the designated research guest.

## Limits

A crossing uses the permanent owner’s water level, while the attached storage can respond later. This representation omits propagation within the flat. A numerical pass cannot establish that routing and local currents are correct.
