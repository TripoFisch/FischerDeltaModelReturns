# Can channel geometry tell us where to delay the tide and where to spread it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-width-transfer-20261231.html) · Forecast verification · 2026-12-31 · completed

A gradual mix of delay and storage beat DSM2 on the first two forecast days at both target sites. The advantage over simple storage depended on which stations we included.

## Question

Will simple width and depth rules transfer to later forecast launches at Grant Line Canal, Rio Vista and the broader network?

## Method

Use six earlier channel inventories based on surveys and modeled water areas to place each channel in the 551-channel network by width divided by depth. Mix a half-hour delay with a storage response using that position. Compare two simpler rules that switch at the median width or width-to-depth ratio.

Check 19 later launches from December 19 through 28, matching issue, reference, publication time and readings. Keep the issued value when a forecast element conflicts with the configured location. Compare the registered alternatives before the additional stress test.

## Measured

Root mean square error, changes within each forecast day, direct comparisons on 22,194 salt pairs, and the effect of omitting stations or publication dates.

## Results

At Grant Line, day-one conductivity error fell from 136.22 to 133.40 µS/cm against 136.65 for DSM2. Day two fell from 135.48 to 133.33 against 135.86. At Rio Vista the corresponding changes were 214.13 to 204.02 against 211.31, and 231.97 to 219.19 against 228.43. Holding the last reading at Rio Vista still did better at 172.09 and 183.95.

Across 23 conductivity sites the mean station error fell by 1.72% on day one and 1.52% on day two. Wins against DSM2 rose from 14 to 16 and from 12 to 13. The median rose slightly. Both threshold rules hurt Grant Line. Neither salinity site beat keeping its starting reading.

Antioch and Emmaton accounted for about 93% of the day-one improvement. Removing those two and the two focus stations left almost no change. When False River was omitted, uniform storage edged out the geometry rule on both days.

## Physics

Broad sections may sustain distinct arrival paths. The results support testing a delayed storage response, but the extra benefit of selecting it by channel shape is uncertain.

## Prediction

The continuous rule cleared the early forecast screen. Its mean benefit over the issued control survived removing any one publication date or station. The much smaller gain over storage alone did not.

## Decision

Move the timing and storage hypothesis to an independent conservative replay. Keep the operating forecast unchanged. Verify the two disputed station mappings separately.

## Limitations

The same season and some of the observations also contributed to earlier fortnight aggregates. Short second days reflect the actual available hourly predictions. We tested the predicted station signal, not the salt flux. We cannot establish a unique mechanism, independent seasonal transfer or two-week skill.

## Reproduction

Follow README.md with the paired archive and channel inventory. Five clock, mapping and stress checks passed. The earlier station operator tests are in delta-tidal-shape-20261231.

## Record history

- 2026-12-31 · 09:50 UTC · Registered channel rules and later launch dates after the earlier discovery tests. SHA-256 400df4f20840da2cd500f605b26a06f97b332f0f557e8004586046b851063695.
- 2026-12-31 · 09:54 UTC · The continuous geometry rule passed the launch comparison. Registered a separate stress test after seeing how much Antioch and Emmaton contributed. SHA-256 fe66fd39c7064711a1b425a4a89f82f1c8bbada2dd85c81b09e4c80238fa2f4b.
- 2026-12-31 · Move the timing and storage hypothesis to an independent conservative replay. Keep the operating forecast unchanged. Verify the two disputed station mappings separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-width-transfer-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-width-transfer-20261231.json)
