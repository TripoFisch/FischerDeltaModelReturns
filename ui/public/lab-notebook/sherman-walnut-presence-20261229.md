# Did the six replays actually include the same flooded tract?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-presence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Five of six historical replays omitted a flooded tract named in the regional configuration.

## Question

The regional setting names McCormack-Williamson, yet the older warm states appear to have neither that pool nor a third flooded area.

## Method

Compare regional declarations, hydro file reservoirs, compiled operating-network pool names and flood cells on each case. Compare effective pool switch to a run that loads native blocks explicitly with the pool disabled. Check the current driver against the authoritative pool list and record the mismatch without changing past inputs or results.

## Measured

Confirm the activation discrepancy on the compiled state before any change. Never duplicate tidal storage. Retrospective audit prompted by the empty pool search.

## Results

Every case named McCormack-Williamson as a tidal pool. Only the November 19 compiled reservoir list and the corresponding transported state contained it. The first five used the same underlying earlier hydro package.

Each state included two flooded blocks, New Hope with 3,024 cells and West of Snodgrass with 75. Neither block represents the missing 627-cell tract. Explicitly requesting the regional ground without its reservoir suppression exposed the third area.

## Physics

The ground loader suppresses a duplicate based on the region setting. A prebuilt file can predate the reservoir even when the accompanying setting requests one.

## Prediction

This changes how we interpret the six existing tests. It does not establish the current public forecast has the same problem.

## Decision

Preserve earlier scores, mark the historical topology difference and test the original native 2D option on missing dates. Do not add another basin to November 19.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-presence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-walnut-presence-20261229.json)
