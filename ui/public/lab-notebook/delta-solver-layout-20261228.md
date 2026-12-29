# Why do identical equations give different tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-solver-layout-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Tighter Newton convergence made the sensitivity to equation order worse.

## Question

Can ordering effects on Newton convergence explain the apparent change when two permanently shut ports are added?

## Method

Run a paired unmodified and shut-port comparison on each date at 1e-6 relative Newton tolerance, two orders tighter than the current setting. Log solver interval splits and compare gate settings and water. Trace the largest EC change back to the first changed steps and compare both to prior unmodified water. Keep the 1e-4 results. If tighter convergence fails, distinguish equation layout from changed stopping criteria by explicitly removing zero-flow ports and merging like apertures before assembly.

## Measured

Require relative L2 at most 1e-5 for flow, volume and station EC in every paired comparison. Whole-series checks must still pass before considering a solver change. Any new opening results at tighter tolerance remain diagnostic and require validation against the same tolerance. Preserve all original identity failures.

## Results

All six nominal and all six 100-times tighter discharge comparisons exceeded the 1e-5 equivalence criterion.

The worst conductivity discrepancy rose from 576.84 to 1,054.28 µS/cm. Rule settings changed on four tighter runs and two original runs.

## Physics

A smaller convergence threshold can trigger more retries and change the integration clock.

## Prediction

Tighter integration increased overall mean paired relative error by 0.039%. The largest full-window station regression was 11.67%.

## Decision

Reject tightening alone. Keep the paired water, rule and subdivision diagnostics.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject tightening alone. Keep the paired water, rule and subdivision diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-solver-layout-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-solver-layout-20261228.json)
