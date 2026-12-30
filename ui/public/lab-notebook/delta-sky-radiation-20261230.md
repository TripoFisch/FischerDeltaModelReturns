# Can archived sunlight forecasts supply the Delta heat balance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-radiation-20261230.html) · Weather and runoff · 2026-12-30 · completed

All seven open Delta issues had 14 days of forecast sunlight. Sixteen sampled six-hour means matched the NOAA source to within 0.40 W/m².

## Question

How much forecast sunlight was available for each of the seven open Delta issues, and does the point extraction match the original forecast energy?

## Method

Use only the seven earlier weather starts and their exact NOAA GFS cycles. Request the Open-Meteo single-run GFS global extraction for MTR 116,114 with the same grid choice and disabled elevation adjustment. Use downward shortwave irradiance averaged over each preceding hour. Retain only intervals inside the 14-day issue horizon with both original surface and atmospheric publication support. Distinguish changes in native cadence and verify energy over native averaging windows.

Directly decode NOAA surface DSWRF on the same Gaussian grid at early and late six-hour blocks for each cycle, including 18 September. Prioritize daytime values and include a sunset or night check. Check whether downward longwave is supplied at that point. Keep it out unless equally supported. Never substitute radiation above the atmosphere or retrieved observations. No thermal model here.

## Measured

Require correct units, monotonic exact UTC clocks, valid finite flux and predating source plus index timestamps. Compare each selected six-hour mean with a predeclared tolerance of 5 W/m² or 3 percent of original flux, whichever is larger. Retain and document failures. If hourly extraction cannot be qualified, investigate direct native intervals or coarser GFS separately with explicit location and support, without relabeling grids.

Report real support, valid intervals, publication margins, air-side variable meaning, direct sample errors, native cadence and driver hashes. Stop for failed timing, unknown units, unverifiable source or missing support. Withhold unverified longwave and any unsupported endpoint. No model changes, production access or protected tests.

## Results

The original listings stopped at model hour 342. The first extraction stopped at missing hour 345. Additional pages confirmed all 5,488 required forecast and index receipts through hour 348. The smallest publication margin was 50 minutes and 54 seconds before issue.

Each run supplied 336 positive or zero hourly intervals from the issue through the end of day fourteen. Across the seven issues this gave 2,352 intervals. Forecast energy over each 14-day period ranged from 102.46 to 345.09 MJ/m².

The 16 sampled surface shortwave averages differed from NOAA by 0.116 W/m² on average in absolute value. The largest difference was 0.3994 W/m². All passed the registered tolerance.

In the 18 September run, the first selected daylight hour averaged 631.0 W/m² against 630.86 in the source. A three-hour interval late on 1 October averaged 584.0 against 584.39. One-hour shifts in either direction missed by 119 to 170 W/m².

The two selected six-hour downward longwave averages were 322.1 and 311.2 W/m². The point service declined both tested longwave variables. A complete longwave input was withheld.

Independent offline replays matched the driver and public receipts. Wrong units, duplicate target times, a late forecast source and a corrupted energy value each prevented a new driver from being written.

## Physics

Averaged incoming sunlight contributes energy in proportion to the interval it covers. The original surface fields support the sign and clock of the forcing. Reflected sunlight and longwave heat exchange remain distinct.

## Prediction

Historical forecast extraction only. No measurement of actual solar forecast accuracy or water-temperature skill.

## Decision

Keep the pinned shortwave input for local heat experiments. Leave downwelling longwave out of this driver and leave all operating defaults unchanged.

## Limitations

Publication timestamps establish the original NOAA forecast availability. Processed point files were obtained on 30 December. Historical retrieval by Sturgeon is unproven.

The original weather cadence becomes three-hourly after model hour 120. The service interpolates 1,566 of the 2,352 hourly values. A verified three-hour average cannot establish the timing within those three hours.

Only selected NOAA grid fields were decoded. The grid point lies about 4.4 km from the requested centre. There is no radiation gauge comparison here and no protected observation period was opened.

## Reproduction

The replay guide lists the original public sources, forecast clocks, native cadence, interval semantics and exact commands. Use the private cache for byte reproduction.

Run verify.py offline and repeat intervals/check.py against the pinned driver. Check the wrong-unit, timing, late-file and altered-energy tests and the partial-window results.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · The six-hour checks passed. Registered an additional within-block timing check for the two selected September daylight intervals before inspecting partial means. The original driver remains fixed.
- 2026-12-30 · Both source checks and offline reproduction completed. The earlier shortwave driver and digest remain unchanged. No model promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-radiation-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-radiation-20261230.json)
