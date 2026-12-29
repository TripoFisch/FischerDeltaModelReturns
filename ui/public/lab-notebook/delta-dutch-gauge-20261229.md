# Can a second station independently check Dutch Slough timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-gauge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The DSJ code and the USGS station are linked. Their two locations do not imply two independent conductivity gauges.

## Question

The historical conductivity and public discharge coordinates differ by about 300 m. What does the nearest independent station really measure?

## Method

Inspect public inventory and duration metadata for 11313433 and DSJ, including chloride, temperature, velocity, discharge and specific conductance where published, without obtaining new challenge observations. Look for evidence of the same instrument, change in operator, timestamps, fixed or mobile offsets. Determine which is valid as a separate hydraulic and salinity reference. Never treat a mirror as a second independent instrument.

## Measured

Document coverage and provenance. Do not substitute one data series for another or move measured locations. Use only explicit independent support for a depth or bank assignment. No unregistered periods.

## Results

The USGS bed survey associates DSJ with 11313433. A separate DWR report lists the older position. The discharge archive supplies a different quantity on a compatible clock.

Channel 274 supplies the common projection. Neither listing identifies the distribution of velocity or salt across the bank.

## Physics

A flow reading can help test a tidal reversal independently of conductivity error. A second publication of the same conductivity signal cannot confirm it.

## Prediction

No second independently verified salt series enters the score.

## Decision

Use discharge for a separate hydraulic comparison. Keep the number of conductivity sites unchanged.

## Limitations

The survey association does not prove that all historical DSJ and USGS instruments were in the same place or time.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-gauge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-gauge-20261229.json)
