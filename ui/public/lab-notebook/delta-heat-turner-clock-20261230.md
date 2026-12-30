# Can the Turner Cut disagreement be traced to the gauge clock or direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-clock-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The Turner discharge disagreement lasted through many consecutive readings. It survived moving the comparison to either end of the channel, using the alternate survey location and averaging five-minute flows.

## Question

Do the observed clock, velocity, orientation or sampling position account for the poor agreement during the modeled rise?

## Method

Verify raw gauge receipts, units, flags and two timestamp fields. Recreate the original quarter-hour sample using channel 172 from node 140 toward node 26. Compare measured velocity with discharge on the same clock.

Check both modeled faces, two archived positions and quarter-hour averages. Compare time shifts and the opposite sign on exactly the same sample times as diagnostic tests only.

## Measured

All 9,251 paired discharge and velocity readings came from the seven open periods. The two CDEC time fields agreed across the available Turner level and current records. A second archive covered 1,905 discharge readings, all within 0.01 cubic metres per second of the first.

## Results

Measured direction agreed between velocity and flow in all 8,669 pairs well away from zero. On the October rise, velocity agreed with measured flow in 143 of the 145 disagreements with the solver. Those disagreements formed 26 runs lasting up to 135 minutes. Only two were isolated.

On 276 common rising quarters, 143 signs disagreed at both 1,571 and 1,270 feet. The two faces gave 137 and 145 disagreements. Taking a modeled flow an hour earlier reduced the count to 73, but the offset lacked support in flow metadata. Reversing orientation yielded 228 conflicts on retreat compared with seven originally.

## Physics

The current can reverse during a gauge interval. An incorrect clock, orientation or comparison location could therefore look like a transport failure.

## Prediction

This was a consistency test of archived measurements, not a forecast comparison.

## Decision

Keep reported flow signs and times. Check water levels separately and investigate hydraulics during the pulse rise.

## Limitations

Velocity and discharge may share processing. The second archive came from the same network and covered only November. Matching date fields cannot establish the absolute time at the instrument.

## Reproduction

Run review_gauge.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · The rising-current mismatch survived the sensor and sampling checks. No timing or orientation change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-clock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-clock-20261230.json)
