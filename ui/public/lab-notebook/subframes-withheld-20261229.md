# Do restored section budgets also recover the intermediate Bay currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-withheld-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Knowing the tide and keeping every quarter-hour channel discharge cut average velocity disagreement sharply, but the worst current shifted further from the reference.

## Question

On the original grid, how close is the extra flux field to an actual intermediate pressure solution?

## Method

Use all existing archived 15-minute solutions between rows 97 and 593 on the original grid as the same-model reference. Restrict the source frames for each comparison to one- and four-hour spacing. Hold the omitted velocities and stages back from the correction. Include every wet reference triangle fitted to the same safe graph. Compare separately against the exact atmospheric and tidal mode fields sampled on the original time grid as an alternative available from the prescribed synthetic forcing.

Use centroid velocity at matched times. Compare the linear snapshot velocity and transport, both graph corrections, and a tide-aware alternative that retains the time-varying synthetic ambient current while interpolating just the pressure corrections. For the last method, calculate the new contact residual relative to the changing known ambient flux. Also test an exact superposition with a quarter-hour pressure recomputation at a small fixed subset of times to confirm reference identities if feasible. Include launch cells and one-ring neighbours separately from the wider Bay.

## Measured

Require lower velocity RMS on original and neighbourhood samples than both linear baselines at each spacing, no appreciable worsening in the 99th percentile or peak, strict local conservation and no excess cost over a direct solution. Track physical inconsistencies. A high velocity match on its own cannot pass the gate.

## Results

Five repeat pressure solutions reproduced the earlier stored velocities exactly. The main hourly comparison held back 372 snapshots and checked 3,647,832 wet triangle centres.

Interpolating velocities gave 0.01226 m/s RMS. Keeping the known tide alone gave 0.00447 m/s. Combining the tide and geometric correction reduced RMS to 0.00194 m/s and the near-contact value from 0.01425 to 0.00419 m/s.

The maximum difference rose from 0.099 to 0.155 m/s. Four-hour interpolation had 0.15639 m/s RMS and a 1.180 m/s peak. The combined estimate gave 0.01894 and 1.273 m/s respectively.

## Physics

The missing background motion matters to the domain average. Enforcing the signed input at the boundary can worsen a local jet.

## Prediction

The exact evolving analytical tide is unusually favourable information. The comparison is with withheld solver output rather than field measurements.

## Decision

Reject direct use of the graph for velocities because the peak and tangential continuity checks failed. Further timing tests would not remove those failures.

## Limitations

The withheld samples come from the same numerical pressure model. Improving a temporal interpolation is not an observed skill gain.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject direct use of the graph for velocities because the peak and tangential continuity checks failed. Further timing tests would not remove those failures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-withheld-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-withheld-20261229.json)
