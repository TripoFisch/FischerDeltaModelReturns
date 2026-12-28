# Does the water arriving at Freeport explain the slough deficit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-upstream-attribution-20261227.html) · River budgets and transport · 2026-12-27 · completed

Both models carried too much water into the slough system in this storm. On 1,208 matches Sturgeon was high by 144.3 m³/s at Freeport and 127.4 downstream.

## Question

How much of the error in summed Sutter, Steamboat and Sacramento flows comes from their common incoming water?

## Method

Replay only the hydraulics of the published November 19 12 UTC event on the local Sturgeon network. Verify the native water hashes against the full previous run. Extract both endpoints and use the midpoint average as a proxy at channels 414, 379, 383 and 421, with matching DSM2 outputs and exact-time FPT, SUT, SSS, SDC measurements. Trace the boundary, side inputs and changes in storage. Compare the measured and modeled sums with Freeport zero and three hours earlier and on complete 25-hour means.

## Measured

Report matched counts, bias, RMS, wrong signs, and error in the net reach change, including gaps. Show skill against a reading held from issue where available. Guard against missing time coverage, sign and area differences. The channel midpoint is a fixed spatial approximation.

## Results

Both models carried too much water into the slough system in this storm. On 1,208 matches Sturgeon was high by 144.3 m³/s at Freeport and 127.4 downstream.

Summed RMS error was 219.24 versus 219.23 for DSM2 and 248.09 against holding each station at issue on 1,246 downstream matches.

## Physics

Over this interval the upstream error dominates the smaller error in net reach change. The local water ledger left 0.0069 m³/s RMS unaccounted.

## Prediction

Sturgeon beat holding the reading on Steamboat and the main stem, but lost at Sutter and Freeport.

## Decision

Keep the model geometry. Isolate upstream forcing before altering the branch hydraulics.

## Limitations

One previously studied storm, modeled section averages, overlapping filtered times and historical gauges with unknown revision dates.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the model geometry. Isolate upstream forcing before altering the branch hydraulics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-upstream-attribution-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-upstream-attribution-20261227.json)
