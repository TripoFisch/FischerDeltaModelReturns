# Can separate weather and upstream river signals carry a better downstream forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-ensemble-bridge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An upper-river ensemble change helped with the nominal issue and hurt with an earlier one.

## Question

A 14-day precipitation forecast may imply a short storm, while persistence projects it to the end. Can the prior issued ensemble provide a more defensible inflow trajectory?

## Method

Read public archived CNRFC Lower and Upper Sacramento forecast products at the November 19 12 UTC issue and earlier eligible issues. Check lead time, official time reference, independent reaches and prior archive support. Compare ensemble medians and clipped central means at common measured timestamps. If the lower product ends earlier, test carrying its change using common upper river leads only, with both delayed upstream anomalies and conditional recession. Preserve the earlier HEFS archive policy. Do not equate unnamed members across basins.

## Measured

Require contiguous issued support, station identity and a defensible propagation delay. Never substitute missing flow forecasts with verification data. Report actual coverage even when it ends before 14 days, and treat original delivery uncertainty explicitly. No change from a single event.

## Results

On the November 19 file, propagating the median Wilkins Slough change with a 48-hour delay reduced the centered late error from 302.5 to 197.7 m³/s. Blending it with a recession gave 186.8.

On the earlier evening issue, the same delay raised the tail error from 374.9 to 396.9 m³/s. The blend gave 292.4. The lower ensemble also ended early. Its November 19 issue provided 264 hours, compared with 240 for the single forecast.

The upper and lower ensembles were summarized separately. No cross-basin member identity or constant storm travel speed was inferred.

## Physics

Wilkins Slough is upstream of major tributaries. Its flow change is an incomplete description of the freshwater reaching Freeport.

## Prediction

A favorable outcome with a later-filed issue failed to transfer to the earlier archive.

## Decision

Do not select the delay on this storm. Retain the lag sweep as a separate development comparison.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-ensemble-bridge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-ensemble-bridge-20261229.json)
