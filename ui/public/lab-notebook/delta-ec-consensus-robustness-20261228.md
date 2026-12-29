# Are any of the five robust methods appropriate to carry forward?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-consensus-robustness-20261228.html) · Delta salinity · 2026-12-28 · completed

Across-tide support helped with the calibration shift but did not protect against a missing increment.

## Question

Independent tests have repeatedly failed near the western edge of the Delta.

## Method

Run omit434 and low437 first on every nominal pass. Use low434, low117 and west434 on those still eligible. Among remaining candidates choose the largest reduction in mean relative error with worst-window loss as tiebreaker. Freeze one method for all 170 tests as in delta-ec-reliability. Reuse only identical starting arrays and same-case runs. Record the first failures and all completed paired runs.

## Measured

Do not promote a physical increment unless every matched and regional test passes across the entire set. No reserve, deletion or live change.

## Results

All three central intervals passed the channel 437 calibration test. Removing the proposed channel 434 increment moved all three from 14 to 13 five-day wins.

With the omission the mean fourteen-day matched errors were 853.019, 853.052 and 853.075 versus 853.079 µS/cm. These small improvements did not offset the lost short comparison.

## Physics

Persistence at one gauge alone cannot establish which neighboring water carried the discrepancy.

## Prediction

None cleared both paired probes.

## Decision

Stop before the remaining tests. Retain the existing physical state and keep its limitations visible.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop before the remaining tests. Retain the existing physical state and keep its limitations visible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-consensus-robustness-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-consensus-robustness-20261228.json)
