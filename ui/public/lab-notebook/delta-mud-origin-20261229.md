# Does the western marsh start too fresh or lose its salt later?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-origin-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The principal miss at Cygnus is sustained low conductivity, already present at issue. The signal at Sunrise Club is less consistent.

## Question

Why is the original replay off by several thousand units of specific conductance at Cygnus and Sunrise Club?

## Method

Use only public pre-start times for any input. Separate last reading, previous tide and last seven days in event and hourly archives. Inspect position, units, duplicate times and flags. Attribute the original model error to 25 h background versus tidal fluctuations. Show observed and predicted change by day and sign and both agency and station-card positions, including late losses and sensitivity to the first six pre-issue hours being absent.

## Measured

No future reading to set a start, extrapolate a boundary or choose a time offset. Freeze exact pre-issue records separately before testing. Keep late-season and legacy guards on the original 43-station and recovered panels, DSM2 QUAL comparison, held values and seven lead periods. Require ≤5% worsening for any 24-reading site-window, positive finite concentrations, balance better than one part per million and improved mean and median in both weeks overall. Include the two extra stations explicitly when testing them. No promotion on the six development replays. Confirm any candidate at separate times.

## Results

Successive 25-hour averages, including the last partial interval, account for 96.8% of the original squared error at Cygnus and 77.5% at Sunrise. Those totals weight observations by their count.

All 12 event series supply a reading at launch. The seven-day histories contain 8,016 usable quarter-hour reports and 1,929 hourly reports. The longest gap is 285 minutes for event data. The post-issue count in the input screen is zero by construction.

The mean error of 4,031 µS/cm across both sites is larger than the 2,642 from holding steady. That headline hides a win over holding at Sunrise and a much greater loss at Cygnus.

## Physics

A persistent deficit can arise from starting water, external supply or later loss. Oscillation error alone cannot account for most of it.

## Prediction

A separate hourly screen also finds a large deficit, 3,977 versus 2,608 µS/cm for holding.

## Decision

Test observed inventory and the rate at which local water is replaced separately.

## Limitations

The two data rates share instruments. The 25-hour split is a decomposition of the observed error, not a fit of individual tidal constituents.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-origin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-origin-20261229.json)
