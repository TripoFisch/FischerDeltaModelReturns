# Can the block representation be made portable when a reservoir is or is not present?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-block-check-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Selecting flooded blocks using the actual compiled reservoir list restores the missing tract exactly once in a test adapter.

## Question

A region switch can disagree with the compiled input. What smallest check would prevent missing or duplicated open water?

## Method

In an isolated test adapter derive inclusion from the actual compiled pool names, compare per-region sets and flag missing files. Verify the output with both frozen package versions and synthetic cases of missing, partial and all pools enabled. Keep the public runtime unmodified. If the block transport works, compare it in both no-storage and paired native pilots as appropriate.

## Measured

Require exact original block lists when all configured pools are present, and no repeated ground blocks. Diagnostic recommendation only. Never change the published forecast from this study.

## Results

The five earlier cases would gain McCormack-Williamson without changing their other blocks. The November 19 list stayed unchanged. With the switch disabled the original block has 627 wettable cells. Of 159 potential boundary faces, eight have crest below 4 m.

Synthetic partial coverage kept the unmatched block and omitted only the one represented by a pool. The trial also checked the all-pool and no-pool choices and rejected repeated block names.

## Physics

The reservoir file and the enabled region option describe different stages of model preparation. They need an explicit consistency test at the handoff.

## Prediction

This is a setup check. Numerical outcomes require their own experiments.

## Decision

Use actual membership in the diagnostic adapter. Preserve both original compiled packages and withhold a runtime change until the dynamic trials are complete.

## Limitations

The mapping is verified here for the single configured pool. A missing required file raises an input error. Other regions need a separate block-to-pool map.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-block-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-walnut-block-check-20261229.json)
