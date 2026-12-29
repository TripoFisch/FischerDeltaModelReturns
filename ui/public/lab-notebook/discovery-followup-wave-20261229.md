# Can a wave moving through the mapped inlet explain Indian Slough’s tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-wave-20261229.html) · Discovery Bay · 2026-12-29 · completed

Finite wave travel through the estimated eastern approach did not explain the observed tide. Removing drag required unrealistic currents.

## Question

How much of the east-side discrepancy could be caused by travel time, distributed storage and resistance between the two model ends?

## Method

Solve the harmonic water equations along surveyed sections. Keep the simulated ends fixed and challenge the resulting surface against the observed semidiurnal component.

## Measured

Complex mismatch in feet, numerical and geometric stability, inferred velocity, depth and flow compatibility.

## Results

Reconstructing the original 12.42-hour signal at the omitted locations agreed to better than 0.000001 ft. The uniform-section analytical check differed by 3.1 × 10⁻¹⁴ m or less and still water remained still. Halving the interval to 1 m changed the nominal phasor by less than 0.000001 ft at all four roughness settings.

Without resistance the peak calculated Froude number on the central trace reached 2.75. An inferred harmonic flow amplitude exceeded the earlier modeled peak by a factor of 11.3. The original single volume exceeded the subcritical check on all six complete periods.

With nominal resistance the same trace stayed below a Froude number of 0.22. East-side vector mismatch in the original configuration rose from 0.210 ft with distance alone to 0.264 ft. The split with inertia went from 0.249 to 0.262 ft. It beat the original on the matched dynamic comparison but lost to its own simpler distance operator on every date.

Nominal resistance gave errors above the split model’s own distance estimate by more than 5% on four full periods. At roughness 0.020 and 0.035 its mean was 0.262 ft to three decimals. Western DBD and previously calculated conductivity were held fixed.

## Physics

The frictionless solution violates its own assumptions. A damped wave fit can be physically milder without recovering the measured eastern phase. This calculation imposes the modeled endpoints, so it cannot repair a wrong entrance boundary.

## Prediction

Rejected for DBI. This tests the dominant tide component only, without a new full forecast record.

## Decision

Do not add this between-endpoint transfer. Prioritize the endpoint levels, genuine inlet geometry and operational routing.

## Limitations

A single harmonic cannot establish total forecast skill. The bed survey is incomplete and eastern demand is unknown.

## Reproduction

Use the pressure study's input directory and python inlet_wave.py. Each record uses only its own measured reference angle. wave-summary records all geometry and friction alternatives. wave-by-case provides the two central resolutions.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Recorded the adverse wave and zero-drag controls alongside analytical checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-wave-20261229.json)
