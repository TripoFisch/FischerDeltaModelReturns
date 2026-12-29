# Why did an internal bookkeeping junction disturb tides far away?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-cut-numerics-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The extra junction reproduces the isolated channel to roundoff. In the regional model the trajectories separate even more when the nonlinear tolerance is tightened.

## Question

Does the split differ within the reach, or do network iteration and gate decisions amplify numerical differences?

## Method

Compare matched convergence settings in each archive and repeat in a single reach with prescribed ends. Keep the original identity tolerances for every pair.

## Measured

Subdivided steps, control decisions, water-level and discharge deviations by site and date and a positive sensitivity control.

## Results

At the original 0.0001 solver tolerance the maximum change in discharge was 154.30 ft³/s on October 3 and 80.32 ft³/s on November 19, repeating the first failed test. Two accepted step counts differed on each run. The logged rule commands were identical.

At 0.000001 the peaks grew to 258.59 and 102.44 ft³/s, with 82 and 4 differing step counts. At 0.00000001 they were 852.84 and 255.74 ft³/s, with 214 and 138 differences. Some command vectors diverged before the issue time. All six peak discharge changes were at Martinez, well away from the cut.

The original prescribed stage held exactly and all new junctions balanced. In all six paired tests with identical prescribed end levels the isolated empty cut changed discharge by less than 0.000000001 ft³/s. A 1% disturbance in initial flow gave a detectable peak of 5.29 or 5.64 ft³/s.

## Physics

The split alone leaves the local channel equations equivalent. Regional differences accompany altered subdivision and operational feedback. This does not prove a single source of the instability.

## Prediction

This is an identity check. There is no field-accuracy advantage to report. A regional storage comparison at this cut would remain confounded.

## Decision

Reject the regional attachment across all three tolerances. Allow only a separately registered isolated branch experiment with both prescribed ends until whole-network reproducibility is established.

## Limitations

Agreement in a replay with two prescribed end stages would validate the local algebra only.

## Reproduction

Use the cut reproducibility note. Each pair contains the original and split monitor digests, count histories, pressure and flow errors and a separately forced reach-level positive control.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The exact regional identity threshold failed at all tolerances. Prescribed-end isolation and disturbance detection passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-cut-numerics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-cut-numerics-20261229.json)
