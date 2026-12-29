# Are the gate sensors too far upstream in the simulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-sensors-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Moving the water-level reading to the gate itself helped on four starts, by just 0.02 m³/s in mean flow error. Moving the velocity reading did essentially nothing. Neither correction made the forecast control competitive.

## Question

The channel is longer than the distance named in the control equations. Does moving the simulated velocity and head readings to the documented positions improve closure and flow?

## Method

At a fixed schedule, move velocity only, head only and both to the documented physical sections. Use modeled water exclusively. Confirm open-period identities.

## Measured

Require lower flow error and absolute net bias on most active starts and check regional salt and flow safeguards. Retain adverse changes.

## Results

The original November 2 test stopped after recording zero calls. The corrected wrapper verified the requested triggers in all 12 reruns. The two fully open October cases use the same gate setting under every trigger rule.

Compared with holding the gate regime at issue, changing velocity alone altered one five-minute step across the four active starts. It left the reported mean National Steel discharge error at 70.57 m³/s. Changing the head location altered five steps and both changes together altered six.

With the revised head location, discharge RMSE moved from 70.569 to 70.548 m³/s and mean absolute bias from 33.250 to 33.220 m³/s on the four active runs. Both measures improved each time. Adding the velocity move gave the same averages. The head change did not change a single counted reversal at the gate or National Steel.

Across six dates the head test scored 1,465 µS/cm in the marsh and 444.93 regionally, versus 1,402 and 433.93 for the untouched reference. It won 13 of 21 matching DSM2 cases. No sensor choice met the regional conductivity and competitor checks.

## Physics

The operator sees almost the same threshold crossings along this short section. The difference in pressure sample location has a repeatable but tiny effect.

## Prediction

Holding a gate schedule forward already misses important changes. Moving its sensors cannot compensate for them. These comparisons use reconstructed boundary conditions.

## Decision

Reject the sensor change as a standalone fix. Keep surface levels at both real faces in the phase diagnostics.

## Limitations

The available siting description is historical and does not certify the live controller. The original issue-time gate ledger lacks delivery timestamps.

## Reproduction

Reproduce the gate schedule tests and follow the sensor commands in recheck-guide.md. Verify the receiver counters for every active case.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Separated the failed initial receiver instrumentation from 12 verified trials. Compared four active starts, two exact identities and the six-date reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-sensors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-sensors-20261229.json)
