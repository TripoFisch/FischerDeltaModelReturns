# Do connected channels share temperature errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-neighborhood-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Flow-weighted interpolation cut overall error by 8.5% while raising error 28.4% at Rio Vista. A smaller correction that accounts for water volume improved every site's average by a small amount.

## Question

Can a network of flowing channels carry thermometer information to unobserved waterways?

## Method

Hold out Mallard Island and Holland Cut together, Rio Vista and Old River at Highway 4 together, and Beldon Landing and Turner Cut together. The other four gauges could contribute if recent and complete enough. Restart once with each estimated water temperature, and let the model transport it independently.

Estimate the water temperature difference from the previous 25 hours of each contributing gauge. Interpolate along active channel ends and pool openings, giving more weight to greater exchange. Try a second version that pulls slowly exchanging water back toward the unadjusted state. A third method assigns regional means using the nearest group by number of flowing links.

## Measured

Compare 43,219 measured quarters at 34 station and start combinations. Each station counts equally within each start. Each of the six starts then counts equally. The final replay is four hours short of 14 days.

Use the same six periods, matching times and gauges as in the heat pulse experiment. Old River at Highway 4 had no scored temperatures on either October start and no recent starting reading on November 2.

## Results

The original fallback averaged 1.052 °C. Using active water connections alone lowered error to 0.962 °C across the six starts, and the nearby regional mean scored 0.966 °C. Both exceeded the 5% limit on deterioration at any station. Error at Rio Vista rose from 0.492 °C to 0.632 and 0.673 °C respectively.

The two largest losses for the connection method at Rio Vista were October 18, from 0.634 to 1.033 °C, and November 2, from 0.253 to 0.604 °C. Old River at Highway 4 and Turner Cut both improved on average. A method can improve the average while missing an important part of the river.

Giving more weight to keeping existing temperatures where water turns over slowly lowered overall error to 1.040 °C. That 1.1% gain survived removing any one period, reached both regions and improved each station's average. The Turner Cut difference was less than 0.001 °C. All three methods improved five periods. October 18 was worse for all three, including a rise from 0.748 to 0.756 °C with the smaller correction.

On the same 42,602 observations, holding the target gauge's last reading scored 0.920 °C. The unadjusted model scored 1.032 °C, connection weighting 0.953 °C and the volume adjustment 1.021 °C. Connection weighting narrowly beat persistence in week two, 1.052 vs 1.055 °C, but lost in days one to three, 0.665 vs 0.425 °C.

All 54 adjusted runs completed with no skipped restarts. The maximum relative heat accounting discrepancy was below nine parts per billion. Eight synthetic tests checked spatial and time exclusion, quality, ties, disconnected paths, limiting cases and heat changes.

## Physics

Connections with large flow in either direction may share a temperature departure. The graph estimates a starting state. It does not use absolute flow for moving water. The original signed discharges govern all subsequent transport.

## Prediction

The primary interpolation and the regional average both miss the Rio Vista safeguard. The exploratory volume adjustment passed the numerical screen. Its 0.011 °C gain is too small for an independent skill claim on six known dates.

## Decision

Reject the two stronger corrections. Keep the smaller volume adjustment for a separate exploratory test with a heat-storing riverbed. Leave the operational model unchanged.

## Limitations

The thermometers represent points in channels, and may drift or miss a local front. No record of real-time receipt was reconstructed. All 3,309 eligible initialization readings were retrieved after the nominal issue in the archived copy.

The same six periods were previously examined. Excluding a gauge from the temperature update gives a spatial check on those periods only. These are development replays, and the reserved forecast studies stayed sealed.

## Reproduction

Use the attached instructions with the approved caches and measurement archive, or run the offline checks on the published summaries. The tables include per-start and per-site results, paired reading counts and the heat introduced at each restart.

## Record history

- 2026-12-30 · Registered before running graph interpolation after the pulse trial exposed opposing thermometer departures in August.
- 2026-12-30 · Completed six starts. The smaller correction passed the transfer checks, and the primary failed at Rio Vista. A separate joint protocol was registered before the final four comparisons were examined.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-neighborhood-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-memory-neighborhood-20261230.json)
