# Testing a missing-current estimate before its results

The first volume projection agrees more closely with the dye but estimates the missing meter poorly. In this new diagnostic the estimate for a missing section can borrow the changing tide at a neighbor. Both study dates remain developmental. This is an offline smoother with measurements on both sides of a gap. No prospective forecast claim is possible.

## Phase calculation

Use a local approximation to the linearized, constant-depth shallow-water equations for velocity u, surface height η and friction rate r.

```text
∂u / ∂t + r u + g ∂η / ∂x = 0
∂η / ∂t + H ∂u / ∂x = 0
k² = (ω² + i r ω) / (g H)
```

The third equation follows for a harmonic proportional to exp(i k x − i ω t). Use the real part of k divided by angular frequency as transit time per metre. For an ideal 12-hour tide this gives

```text
lag per metre = sqrt((1 + sqrt(1 + (r/ω)²)) / (2 g H))
```

Use reconstructed area divided by wetted top width for H. Infer a drag factor from the ratio of Renton friction velocity to mean velocity squared, then linearize the quadratic drag term around a steady speed Um equal to river inflow divided by local area. This gives r = 2 (u* / U)² Um / H. The approach ignores background advection, width transitions, channel reflections, varying roughness and finite wave amplitude. The velocity signal need not have the phase of this one idealized wave.

## Comparisons and checks

Test zero lag, 1 m/s, no friction, half, full and twice the nominal friction rate. A separate full-friction case transfers the anomaly from the local river speed with an exponential amplitude change based on the imaginary part of k, limited to a factor of two in either direction. Use the travel time from the estimated upstream-moving phase at the target instant. At each target combine the nearest supported records in space after adjusting the times. If only one side exists, use its nearest section. Use extended endpoints only when no source is in time range. Keep the all-sample, overlapping and two-sided subsets separate.

Recheck the [conservative projection](scope.md) with a prior velocity scale of 0.10 m/s at sites lacking a current record. Test 0.045 and 0.20 m/s. The separate case where no source station has direct support uses 0.50 m/s. Keep recorded velocities as direct inputs in an interpolation control. Withhold a complete meter in turn. Scramble its observations by replacing every value by 12345 and require the computed hydraulic result to remain exactly identical. Fit no inputs to dye or to the missing readings.

Use the earlier physical and scoring criteria, including a 15 m mesh check. Count every site and screen the eight-site September result in addition to the earlier seven-site comparison because missing the marginal rise matters. The weak signal remains uncertain. Require smaller held-meter errors, reliable direction and materially better tracer agreement at both tides. Do not select by one error statistic.
