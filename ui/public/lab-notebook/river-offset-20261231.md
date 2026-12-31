# Can a quieter reach retain a real flow offset without missing a surge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-offset-20261231.html) · Forecast scoring · 2026-12-31 · completed

Keeping a measured offset until inflow guidance departs from its initial value passed the station checks. Over shared starts, the median flow error dropped from 3.114 to 2.970 m³/s. It still needs a routing test.

## Question

Can the previous guidance error distinguish a persistent operating offset from real changes in flow?

## Method

We tested three ways to join the last reading to the incoming forecast. One learned a persistent difference from earlier agency issues, one removed the starting difference as the forecast changed, and one weighted guidance and persistence by their earlier errors. We froze the rules and estimates before verifying each against identical measured hours.

The reference join used a documented start-time reading and removed the starting difference over a day. The operational forecast remained a separate control. All 182 archived control errors reproduced. Earlier fits used only station readings both observed and received by each nominal start.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

On 18,071 paired observations the change-based join gave median error 2.970 against the one-day join at 3.101, published forecast 3.114 and incoming guidance 3.136. It beat incoming guidance at 12 of 14 stations, as did the plain one-day join. Pooled absolute error fell from 3.92 published to 3.33. The same method improved three-day median and absolute errors in both tested periods and passed the protected tails.

The completed 14-day median over 14 gauges was 3.458 m³/s against the original 3.774 and strict holding at 3.505. At Gridley it moved from 7.167 to 0.716, still above holding at 0.706. Stevinson went from 1.828 to 1.029. Marysville moved from 3.646 to 3.633 but Modesto worsened from 1.643 to 1.712.

On the 42 newest station starts with a matching pair of numeric input values, the median gain was small, 18.629 to 18.610. Historical offset learning failed the early error and shared win checks. Reliability weighting lost on the later high-flow tail and increased the newer median to 25.244.

## Physics

When the incoming forecast stays flat far from the latest gauge reading, a clock-based changeover can lose an actual operating offset. Testing departure instead of elapsed time protects that state. It can also preserve a bad reading.

## Prediction

This is a forecast at each input gauge, with no downstream response. The published forecast comparison includes the routing difference. The plain reference join isolates the proposed change at the station.

## Decision

Reject the earlier-error and reliability rules. Advance only the change-based candidate to a routed test of independent gauges and larger operating changes.

## Limitations

A station-level proposal has no independent mass-conservation test. A consistent gain over the provider may reflect use of more recent measurements. A persistent sensor error can resemble an operating offset.

The 14-day starts share targets and involve earlier releases. After provider coverage, the last candidate estimate is held as in the reference. The tests do not cover all hydrologic conditions. No sealed evaluation dates were opened.

## Reproduction

Add tools/validation, river_offset, river_guidance, river_response, river_memory, salt_vintage and salt_provenance dated 20261231 to the import path with the repository Python modules. Run offset.py with paired.jsonl, original issue archives, family.jsonl, the ledger file and a fresh output path. Then use score.py with the new directory, the observation snapshot and river_guidance station scores.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject the earlier-error and reliability rules. Advance only the change-based candidate to a routed test of independent gauges and larger operating changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-offset-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-offset-20261231.json)
