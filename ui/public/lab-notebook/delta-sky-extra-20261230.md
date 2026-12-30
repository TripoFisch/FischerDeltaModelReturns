# Can a separate September weather run extend the Delta heat test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-extra-20261230.html) · Weather and runoff · 2026-12-30 · completed

The 18 September forecast passed every source timing and air temperature check for 112 three-hour weather points.

## Question

Can the same archive checks support the 18 September 2026 Delta heat issue?

## Method

Only use the documented open 18 September 2026 start, 08 UTC. Select the GFS cycle at least six hours before the issue, as in the six previous open runs. Apply unchanged atmospheric and native surface source publication, grid, coordinate, units and target checks. Use the MTR 116,114 location and nearest Gaussian GFS global cell. No observational data or solver results in this experiment.

## Measured

Check actual source and index timestamps for 112 native three-hour slots. Compare NOAA surface GRIB2 values at model hours 18 and 342 to the dated point extraction. Require air agreement within 0.3 °C and check vector wind, humidity-derived dew point and final cloud intervals independently. Record exact support, driver digest and repeated offline checks. Withhold a weather driver on unavailable sources or failed timing, units or temperature checks.

## Results

For the 08 UTC issue, the latest required NOAA source or index appeared at 05:07:23 UTC. All 448 entries for 112 three-hour targets on two grids were present and early.

The extracted point differed from NOAA by 0.05 and 0.06 °C at model hours 18 and 342. Wind agreed within 0.047 m/s and dew point within 0.168 °C. Both cloud samples were clear.

Two offline replays reproduced six summaries and the private weather driver. The driver starts an hour after issue and ends at hour 334.

## Physics

Native forecast fields preserve their timing and units for heat studies. The clear samples leave cloud averaging uncertain.

## Prediction

Verifying the atmospheric input does not establish air or water forecast skill.

## Decision

Retain this weather driver for a separate local heat experiment. Keep the operating model unchanged.

## Limitations

The processed archive was retrieved in December. Historical publication of the underlying NOAA forecasts does not prove historical point ingestion. Two early and late samples cannot verify every processed field.

Both cloud intervals were clear. The September period has been studied previously and provides no new independent year or protected test.

## Reproduction

Run extract.py with a private public-data cache. Verify offline with verify.py. The guide documents sources, matching, retrieval time and coverage.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Checked all source receipts and repeated the single-cycle extraction twice offline. No thermal model or public settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-extra-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-extra-20261230.json)
