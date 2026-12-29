# Would small sensor shifts change the hydraulic decision?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-observation-stress-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Clock shifts and two-sided scaling preserved the main Threemile flow gain and most of the large salt losses.

## Question

How sensitive are the local wins and the largest downstream losses to uncertainty at the gauges?

## Method

Keep the official comparisons unshifted. For the three Threemile resistance tests, perturb observed flow by each combination of minus ten, zero or plus ten percent and a single quarter-hour early, on time or late. Use only interior pairs, preserving gaps. For every candidate and every conductivity station with 24 readings use the unmodified, minus three percent and plus three percent verification series. Recheck after excluding the single point with greatest absolute change in squared error, once per station run. No flag changes or replacements in the primary data.

## Measured

Report robust wins, robust losses and sign ambiguity on supported runs. Check whether downstream losses above five percent survive every conductivity sensitivity. These are stress tests around historical instruments, not accuracy specifications. No model decision can be reversed on the strength of a shifted gauge.

## Results

The weakest mapped-path improvement in any single flow stress test was 13.43%. Of 28 whole-run conductivity losses larger than 5%, 25 remained over that threshold in every sensitivity. The bend case retained 63 of 67 large losses.

The influence test removes only the reading that changed the squared-error difference most, for this secondary comparison. The main scores keep all eligible samples.

## Physics

A single spike is unlikely to explain the pattern. Drift, persistent bias and location differences remain possible.

## Prediction

These perturbations measure sensitivity. They provide no probability of a sensor fault.

## Decision

Keep the original comparison. Show both fragile and consistent outcomes. Do not shift the clocks or change measurements in the benchmark.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Keep the original comparison. Show both fragile and consistent outcomes. Do not shift the clocks or change measurements in the benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-observation-stress-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-observation-stress-20261228.json)
