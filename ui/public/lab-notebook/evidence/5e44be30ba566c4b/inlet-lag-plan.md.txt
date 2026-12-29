# Does a finite filling time stop a shallow flat borrowing water instantly?

Large flats respond instantaneously to one very small owner. How much could physically delayed storage change the pressure, flow extremes and gauge errors?

## Design

Use the same 100 m and 200 m mobile grid, Rijkswaterstaat data, 3 m cutoff, registered physical opening and pressure iteration as the verified velocity control. Keep the exact stage-dependent volume of every 20 m parcel at uniform equilibrium and identical initialization at each launch. No new field observations. Use the measured deep-core volume plus a separate shallow storage curve for each existing owner. Keep volume change in the same implicit continuity equation as every gate and intercell flux.

Verify constant uniform levels at −2, 0 and +2 m and global equality to the original storage at every tabulated elevation. The area and volume partition must have nonnegative stage derivatives and no lost nominal water. Check a nonuniform synthetic pressure field for weighted storage equality, positive finite mobile water and bounded internal storage. Score the two development periods under the identical registered station and current checks, at 300 s on both 100 m and 200 m. Do not reinterpret a numerical, negative storage or tide failure as a successful correction.

At every mobile cell let C be the sum over incident permanent faces of width times √(g times depth). Compute a fixed response time as passive plan area at the upper volume table limit divided by C. This represents the communication time of a water-level perturbation through available wet openings. The parameter derives from geometry before the replay. Do not tune it from the hydrographs. Exchange towards each cell’s existing passive equilibrium volume with one backward Euler step, conserving the transfer exactly and admitting no passive flow that would give negative volume. Verify the monotonicity of the actual exchange for every replayed step. Keep the full mobile pressure operator unchanged.

## Evidence and decision

Compare the temporal relaxation to the analytic discrete solution of a step in stage. A shorter step must approach the underlying exponential. Require no numerical release against the passive volume difference. The source estimate is a scale argument, not a calibrated residence time.

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

## Calendar and protection

Use the 2019 Rijkswaterstaat bed, water-level source files and numerical methods already archived by the Dutch and Zeeland studies alongside Sturgeon 2.1.3. Use only their familiar continuous ordinary and Storm Pia development records. Their original interval with incomplete spin-up remains excluded. Never load the recent independent transfer records in tuning. Request no new observations. No 2025, C97 or other protected campaign. Keep original plans and outputs intact. No changes to production, deployment or public scoring. Run all numerical comparisons on the designated research guest.

## Limits

The response presumes that the permanent faces set the limiting supply to each flat. It has no additional lateral flow paths and no momentum on the shelf.
