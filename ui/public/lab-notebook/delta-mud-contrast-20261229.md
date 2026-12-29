# Could tide-conditioned inverse transport recover an isolated salt pool?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-contrast-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The tide-aware inverse protects the main Delta better but scarcely changes the western miss.

## Question

A smooth correction may diffuse measured information across a tide gate. Can we send it only to water that actually visits the instrument?

## Method

Use the existing prior five-minute advection and transport weights, extend to western meter positions without feeding later observations, then compare isolated and joint inversion with original posterior at the same start. Stop if an independent historical match fails. Compare mass-limited, joint and isolated maps. No value inferred from the scored dates. Preserve both extra station diagnostics and all broad controls.

## Measured

No future reading to set a start, extrapolate a boundary or choose a time offset. Freeze exact pre-issue records separately before testing. Keep late-season and legacy guards on the original 43-station and recovered panels, DSM2 QUAL comparison, held values and seven lead periods. Require ≤5% worsening for any 24-reading site-window, positive finite concentrations, balance better than one part per million and improved mean and median in both weeks overall. Include the two extra stations explicitly when testing them. No promotion on the six development replays. Confirm any candidate at separate times.

## Results

An isolated western inverse reduced mean station error from 4,031 to 4,008 µS/cm. The combined inverse reached 4,009. Both beat holding in just four of 12 comparisons.

The combined case improved 207 of 233 original comparisons with 12 of 15 strict DSM2 wins. Its week-two relative error fell 0.214%. Forcing the change to a uniform neutral inventory caused 29 large window losses, one fewer win against holding and an additional failure among recovered stations.

## Physics

A bounded inverse can recover information close to the gauges without reaching enough upstream storage. It cannot determine the unknown initial inventory everywhere.

## Prediction

The joint result survives the ordinary screen with little improvement at either western site. The neutral shift fails.

## Decision

Retain the ordinary joint inverse as a control. Test whether the broader week signal can coexist with it and retire the uniform shift.

## Limitations

Neither location had the benefit of a contemporaneous independent salinity profile. The matched competitor panel uses other stations.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-contrast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-contrast-20261229.json)
