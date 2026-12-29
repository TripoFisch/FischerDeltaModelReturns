# Do occasional hydraulic retries choose the distant salt peak?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-adaptive-step-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Raising the iteration limit and scheduling shorter steps reduced some differences between equivalent channel layouts. Neither removed the problem on both dates.

## Question

Can the solver recover the same answer on physically equivalent networks by resolving nonconvergence or sharing a time grid?

## Method

Trace retries against the reference. Test stricter iteration effort and common physical substeps at the unchanged operating cadence.

## Measured

Failure mode and location, time-step history, control differences, tide, flow, salt, budgets and runtime.

## Results

The isolated solver reproduced the archived unmodified layouts exactly. The October 3 undivided run rejected steps 4,423 and 4,712 after 40 iterations at source node 197. The paired layouts disagreed at Tom Paine by as much as 318.66 µS/cm. The August 19 pair needed no retry at the standard limit, yet exchanging branch assignment in the separate test produced a large salt change.

Raising the ceiling to 80 or 160 removed the October retries. Both pairs still differed by 0.1642 µS/cm at Roaring River, above the 0.1 tolerance. On November 2 the difference remained 0.6928 µS/cm at Roaring River even with the 80-iteration limit and no retries.

Dividing the union of October's failure times on both layouts produced fresh retries at other steps. The difference at Tom Paine was still 318.77 µS/cm. On November 2 a common division at step 3,848 reduced the maximum water-level discrepancy from 0.000227 to 0.0000163 ft while leaving the 0.6928 µS/cm discrepancy unchanged.

Using two 150-second hydraulic steps with unchanged five-minute controls left eight and three extra subdivisions on October 3. The salt difference still reached 276.83 µS/cm. These two runs took about 207 and 339 seconds on a shared guest. The clock fixture passed at two and four subdivisions. We stopped full network refinement at two to prioritize field tests of the separately diagnosed inlet law.

## Physics

Solver retries can change time-weighted sources, but neither eliminating nor synchronizing them guarantees the same state. The independent endpoint check at node 197 identified an unstable direction choice.

## Prediction

The undivided and divided controls failed the numerical consistency limit. No field ranking follows from a change of clock or iteration budget.

## Decision

Reject forcing common retry times or raising the iteration limit as a remedy. Retain the rejection trace and the analytical clock check.

## Limitations

Same-step diagnostics include information unavailable at issue. They cannot be candidate forecasts.

## Reproduction

Run adaptive_build.py in the isolated offline tree. Run adaptive_cases.py for the October and November adiag pairs, then a80 and aunion on both dates and a160 for October 3. Repeat the t suffix after each undivided case. Run adaptive_clock.py check, then October a2 and a2t. Run node_recheck.py adaptive for October and node_recheck.paired with name adaptive-rest, date nov02, adiag, a80 and aunion pairs, and law set to false.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the private binding and the two numerical alternatives. The common retry schedule could not recover equivalent pressure and conductivity.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-adaptive-step-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-adaptive-step-20261229.json)
