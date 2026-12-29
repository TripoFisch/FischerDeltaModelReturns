# Can one instrument correct both sides of the marsh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-start-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Both local instruments help the start. Cygnus accounts for much more of the gain.

## Question

The two stations are close on the map but communicate through the tidal channel network. Initializing in straight-line distance can put salt into the wrong parcel.

## Method

On the ordinary channel graph build a minimum roughness interpolation in cross section over reach length, grounded to zero correction at every original observation and exterior stage. At SNC and CYG impose only the pre-issue observed-minus-modeled background over 25 h. Never let these stations participate in their own excluded tests. Run both together or each alone. Test calibration and leave-one-out transfer, balance of initial salt, all original and extra gauges separately, and regional effects. No changes to the water solver.

## Measured

No future reading to set a start, extrapolate a boundary or choose a time offset. Freeze exact pre-issue records separately before testing. Keep late-season and legacy guards on the original 43-station and recovered panels, DSM2 QUAL comparison, held values and seven lead periods. Require ≤5% worsening for any 24-reading site-window, positive finite concentrations, balance better than one part per million and improved mean and median in both weeks overall. Include the two extra stations explicitly when testing them. No promotion on the six development replays. Confirm any candidate at separate times.

## Results

The two-site graph analysis lowered mean station error from 4,031 to 3,228 µS/cm, improving 11 of 12 full periods. Cygnus alone produced 3,259 and Sunrise alone 3,899.

Cygnus alone increased error 19.9% at Sunrise in the first two days of the October 18 replay. Using both still worsened Sunrise 5.10% on days 3–5 of November 19.

The paired update beat holding only five times in 12. Across the wider network it made mean station-relative error slightly worse in week two.

## Physics

Graph smoothing transmits a persistent offset but shares information across channels that need not exchange on this time scale.

## Prediction

The local improvement is material. Both the short-window and week-two checks prevent promotion.

## Decision

Reject the ungated 25-hour correction. Test longer memory and the actual tide-by-tide flow direction.

## Limitations

The new western stations help form the initial state in this experiment. Their after-issue records are scored separately from the original eight exclusions.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-start-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-start-20261229.json)
