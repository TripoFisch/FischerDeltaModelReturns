# How much of the result comes from lateral grid width?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-resolution-20261229.html) · Cross-section flow · 2026-12-29 · completed

Changing the mesh moved laboratory discharges enough to block adoption.

## Question

Thin cells next to a vertical wall may experience very large local friction. Can the bulk rating be trusted?

## Method

Test each prescribed transfer closure on nominal 48, 96 and 192 strips across the surveyed width with exact extra cuts at survey breaks, zone boundaries and water edges. Include flat, stepped, asymmetric, rough and steep cases. Retain 96 as the primary resolution regardless of result. Report convergence of discharge and main-stem flow fraction, cumulative force errors, uncertainties and solver failures. Compare selected natural sections after locking all field methods.

## Measured

Flag extrapolation concerns when the 96-to-192 change exceeds 1 percent in discharge or 1 percentage point in core flow fraction. No cherry-picking a different grid after the result.

## Results

Doubling the 96-strip mesh to 192 changed discharge or core fraction beyond the registered threshold on 86 of 304 laboratory measurements with velocity shear. The largest relative discharge change was 9.02 percent and the largest shift in core share was 1.53 percentage points.

With the same closure the 127 field pairs stayed inside the tolerance. The largest field discharge change was 0.43 percent. The harmonic sensitivity exceeded the tolerance on seven field rows. Both original lumped controls were stable.

## Physics

Agreement of integrated area and wall length does not ensure that distributing drag among individual strips is independent of strip width.

## Prediction

The large laboratory changes invalidate a general numerical convergence claim even when field cases look stable.

## Decision

Investigate drag assigned to the edge of a narrow wall cell. Keep the registered grid result visible and require a new experiment before changing that treatment.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-resolution-20261229.json)
