# Does weekly memory help when the tide changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-season-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A week of earlier salt history substantially reduces western error without exceeding the local five-percent screen. The rest of the network still blocks it.

## Question

A single tide cannot set summer background if the salinity front crosses the site.

## Method

With the same network interpolation and controlled starts test an earlier cutoff of six hours, the last seven days, a last isolated value, and a robust fit of baseline plus daily and twice-daily tidal modes. Preserve the original time resolution and use a common issue state. Repeat with original station positions and hourly verification. Diagnose each failure without tuning.

## Measured

No future reading to set a start, extrapolate a boundary or choose a time offset. Freeze exact pre-issue records separately before testing. Keep late-season and legacy guards on the original 43-station and recovered panels, DSM2 QUAL comparison, held values and seven lead periods. Require ≤5% worsening for any 24-reading site-window, positive finite concentrations, balance better than one part per million and improved mean and median in both weeks overall. Include the two extra stations explicitly when testing them. No promotion on the six development replays. Confirm any candidate at separate times.

## Results

Average error falls from 4,031 to 3,169 µS/cm at the two stations. The final day improves from 3,971 to 3,501. Holding wins seven of 12 full comparisons and has lower overall error.

The last observation alone gives a slightly lower 3,161 but worsens four window comparisons by more than 5%. Filtering tidal swings gives 3,171 with one such loss. A six-hour earlier cutoff gives 3,220 with none. The hourly archive also favors the week over the initial model, 3,110 versus 3,977.

On the 43-station panel, the week update increases week-two mean relative error by 0.006%. It also gives up a little on matched DSM2 error.

## Physics

The weekly history limits sensitivity to tidal phase. It cannot carry salt through the branches once other water arrives.

## Prediction

A lower western average does not excuse a wider regression. The worst primary western loss under the weekly alternative reached 4.91%.

## Decision

Retain only the week design for further work in combination with a wider correction. Keep existing operations.

## Limitations

Short gaps and the two alternative map positions were checked. Revised archive data are not original arrival-time feeds.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-season-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-season-20261229.json)
