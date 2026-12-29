# Could the missing inner survey alone explain the east-side conflict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-limits-20261229.html) · Discovery Bay · 2026-12-29 · completed

No static division of the available pressure drop rescues eastern DBI in either divided-basin proposal against the previous projected-stage score. This holds separately on every date.

## Question

Can any passive pressure profile recover the earlier eastern tide fit while keeping the western improvement?

## Method

Use a model-independent bound over the full interval of static endpoint head fractions. Test both common operators and a fixed existing score.

## Measured

Feasibility across six dates, the hourly check, three bands, both gauges and their difference.

## Results

Compared to the existing fixed station score, the smallest possible excess squared DBI error for the split without inertia was 0.00574 to 0.00922 ft² across six periods. With inertia it was 0.00657 to 0.01053 ft². Every excess stayed positive even allowing the most favorable static fraction separately by date.

When the original model also uses the same alternative interpretation, the split without inertia can pass the joint checks in just 2.57% of the possible unit interval by length. This fraction is a measure of the feasible set, not a probability. The split with inertia and the single volume with inertia never pass the joint test.

Analytical boundaries, each intervening interval and 1,001 independent grid points were checked in all six comparisons. The single volume with inertia can match DBI by itself on each date but cannot meet all three gauge tests together.

## Physics

Missing positive resistance alone cannot close the gap with existing endpoint stages. This result does not cover changing stage gradients during a tide or moving water between different nodes.

## Prediction

None of the static alternatives simultaneously recovers the original fixed-site score and passes all paired level tests.

## Decision

Keep the earlier instrument and model. Seek direct entrance pressure or flow observations before changing connectivity.

## Limitations

This bound applies to time-independent profiles between the archived endpoint states. The procedure cannot identify a physical pressure law.

## Reproduction

Run python inlet_limits.py using the same input records as inlet_pressure.py. The fixed comparison uses the archived profile fraction. Shared fractions apply equally to both models.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the global static feasibility bound and retained the opposing matched-support result.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-limits-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-limits-20261229.json)
