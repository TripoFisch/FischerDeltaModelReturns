# Which hydraulic equation changes the adaptive clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-divided-steps-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The nominal adaptive solver retried steps almost exclusively near Discovery Bay.

## Question

Why can tighter Newton convergence increase the salinity sensitivity of a remote slough?

## Method

Instrument a private build to log the first rejected step and offending component for every subdivision, including internal halvings. Repeat the unmodified and closed layouts at the original tolerance. Confirm both controls, compare timing with gate histories and identify whether the first flow difference precedes the first change in subdivisions. Log the first changed settings and the affected station. Pair the previous 1e-6 convergence runs.

## Measured

Require diagnostic build to match the existing water and EC checks to 1e-5 or better, report unresolved inputs and failures. Trace only on the frozen development windows. No site specific adjustment.

## Results

The original unmodified water solution retried five external steps over six runs. The closed layout changed the subdivision schedule on every run.

In September the first changed subdivision was step 1,004. Settings diverged at step 1,089 and the largest EC gap occurred at Tom Paine Slough. Both indices start at zero.

## Physics

The trigger locations line up with a reservoir that has a single one-way free opening. The remaining retry involved another channel.

## Prediction

Diagnostics reproduced the archived current-tolerance controls.

## Decision

Investigate the direction constraint directly. Keep the adaptive integrator as the reference.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Investigate the direction constraint directly. Keep the adaptive integrator as the reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-divided-steps-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-divided-steps-20261228.json)
