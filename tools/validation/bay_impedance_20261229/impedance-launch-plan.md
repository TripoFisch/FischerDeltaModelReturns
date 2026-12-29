# Can a moving launch offset stay on its mapped channel axis?

Why does one velocity reversal remain at channel 464 in the joint profile, and can it be avoided without moving the launch to the middle of an entire mesh edge?

## Design

Keep the bounded endpoint plus interior candidate from the preceding tangential study fixed. Its 7.5-second dynamic distance with 1 mm floor failed at opening 27 and forcing row 148. The previously registered center alternative passed sign. Report distance and speed at every existing sign failure, including the fixed offset. Keep the original errors and mean-depth sensitivity. Use projected coordinates as double precision, as in the earlier Rust travel test.

At the original axis intercept first remove the 1 mm floor in favor of a 1 µm numerical guard. Independently use a bound on the direction of the actual normal velocity on the line from intercept to proposed location. Degree six along a straight segment allows interpolation in the Bernstein basis. If all seven coefficients preserve at least one half of the face-normal speed, retain the point. Otherwise halve the proposed distance at most 20 times. Report failures below 1 mm and 1 µm separately. Check recovery at interleaved locations and independent dense samples plus containment and crossing assignment.

As a different alternate, distribute launch in four Gauss positions along each opening using local depth times quadrature weight as the share of total volume. Apply the same guard and no depth-independent clamping of shares. Also retain the previously tested center launch as a separate benchmark. Record the number of crossings routed to a different nearest opening, dry states, edge displacements from the axis and any sign errors. Recompute all existing time frames and geometries. Do not pick the best position by row except the declared shortening rule.

## Evidence and decision

Require all active velocities to point in the right direction at every retained launch, strictly inside the face triangle with the same assigned opening. Record submillimeter steps separately. Require all four weighted positions for the distributed version and normalized fractions within 10⁻¹⁰. A method that needs steps below the original floor is for numerical study only. No new periods are reserved here.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

An instantaneous sign check cannot establish later particle trajectories or prove a location offset smaller than real geometry uncertainty. The polynomial argument holds exactly for exact arithmetic. Here its coefficients and independent checks use floating point.
