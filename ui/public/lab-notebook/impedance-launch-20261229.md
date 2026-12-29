# Can a moving launch offset stay on its mapped channel axis?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-launch-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

One minimum setback overshot a nearly stationary current. A bounded move along the channel axis corrected it.

## Question

Why does one velocity reversal remain at channel 464 in the joint profile, and can it be avoided without moving the launch to the middle of an entire mesh edge?

## Method

Keep the bounded endpoint plus interior candidate from the preceding tangential study fixed. Its 7.5-second dynamic distance with 1 mm floor failed at opening 27 and forcing row 148. The previously registered center alternative passed sign. Report distance and speed at every existing sign failure, including the fixed offset. Keep the original errors and mean-depth sensitivity. Use projected coordinates as double precision, as in the earlier Rust travel test.

At the original axis intercept first remove the 1 mm floor in favor of a 1 µm numerical guard. Independently use a bound on the direction of the actual normal velocity on the line from intercept to proposed location. Degree six along a straight segment allows interpolation in the Bernstein basis. If all seven coefficients preserve at least one half of the face-normal speed, retain the point. Otherwise halve the proposed distance at most 20 times. Report failures below 1 mm and 1 µm separately. Check recovery at interleaved locations and independent dense samples plus containment and crossing assignment.

As a different alternate, distribute launch in four Gauss positions along each opening using local depth times quadrature weight as the share of total volume. Apply the same guard and no depth-independent clamping of shares. Also retain the previously tested center launch as a separate benchmark. Record the number of crossings routed to a different nearest opening, dry states, edge displacements from the axis and any sign errors. Recompute all existing time frames and geometries. Do not pick the best position by row except the declared shortening rule.

## Measured

Require all active velocities to point in the right direction at every retained launch, strictly inside the face triangle with the same assigned opening. Record submillimeter steps separately. Require all four weighted positions for the distributed version and normalized fractions within 10⁻¹⁰. A method that needs steps below the original floor is for numerical study only. No new periods are reserved here.

## Results

The failing flow was −0.000615 m³/s. The face speed was about 0.94 µm/s and the point 1 mm away was already moving the other way at 0.54 µm/s.

Checking the direction throughout the short line and halving the setback as needed changed one of 4,572 opening-times. A distance of 0.25 mm passed. Every guarded point stayed in the designated triangle and nearest opening.

A simple smaller floor required a minimum 7.08 µm. Centering each opening passed the sign test but moved positions by up to 73.6 m. Four depth-weighted points passed with up to 226 m displacement and two submillimeter steps.

## Physics

The shortest travel is smaller than the geographic precision of any input here. The result describes numerical placement at one time, with no measured particle transport.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Keep the bounded line check for numerical study. Require full moving trajectories and independent observations before using this profile in the forecast.

## Limitations

An instantaneous sign check cannot establish later particle trajectories or prove a location offset smaller than real geometry uncertainty. The polynomial argument holds exactly for exact arithmetic. Here its coefficients and independent checks use floating point.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the bounded line check for numerical study. Require full moving trajectories and independent observations before using this profile in the forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-launch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-launch-20261229.json)
