# How much could a one-hour reporting ambiguity affect Bay salinity errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dst-reconstruction-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Moving summer readings by an hour can manufacture a different winner. The original JSON clock remains the supported interpretation.

## Question

A change in timestamp interpretation could move the measured tide relative to both solvers. What changes when only the verification clock is challenged?

## Method

Keep Sturgeon, DSM2 and hold predictions fixed. On sites traceable to the feed test declared UTC and a one-hour earlier or later summer observation, with Gregorian Pacific conversion boundaries and a common complete three-way mask. Score all station periods by duration. Include the two standard-time periods as exact placebos and common agency dates, report shifts in matched errors and win counts for both solvers. This is a measurement sensitivity, never select a clock from scores.

## Measured

Require unchanged standard-time, no mixing of sources and explicit counts of dropped samples. Leave the public benchmark unchanged. No time change is eligible on forecast error alone.

## Results

On the common mask the overall average station RMSE was 433.03 µS/cm on JSON time, 436.88 with earlier labels and 472.69 with later labels. The held-reading win counts were 96, 98 and 94 out of 231.

At the five closer QUAL matches the earlier clock looked better for both models. It changed Sturgeon from 607.65 to 571.03 µS/cm and QUAL from 615.84 to 579.56. Sturgeon’s count rose from 10 to 11 of 15. The later clock gave 741.02 versus 748.53.

The two standard-time periods have no time shift under either interpretation. The synthetic scenarios did not change a model value.

## Physics

Independent JSON verification supports the original clock. A time-label change is not a hydrodynamic correction.

## Prediction

Some apparent forecast gains can come solely from moving the measured tide. The complete comparison does not support relabeling.

## Decision

Reject summer relabeling of the JSON archive. Keep the three-mask timing challenge as a check on future measurement work.

## Limitations

Comparisons use the intersection of all three scenarios. They differ slightly from the untrimmed station scores.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dst-reconstruction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dst-reconstruction-20261229.json)
