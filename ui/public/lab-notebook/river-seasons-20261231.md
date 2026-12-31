# Will the river improvements survive a year of changing flows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-seasons-20261231.html) · Forecast verification · 2026-12-31 · completed

The daily timing adjustment beat agency guidance at nine of ten gauges in monthly replays. Four more San Joaquin gauges were missing because the older agency files repeated their columns. The study did not meet its seasonal coverage requirement.

## Question

Do changes to the starting flow and travel timing still help across seasons at all fourteen river gauges?

## Method

Request the original 12 UTC deterministic California Nevada River Forecast Center files on days 7 and 8 of each month from December 2025 through November 2026. Add November 27–30, 2026 for a separate test with readings actually received. Use the six groups and fourteen gauges from river-offset. Require exact ZIP identity, a unique flow column, the expected cycle and a server modification time by the following midnight. Archive source and checksum. Missing issues remain missing.

Start at the midnight after each selected issue on day eight. Also use the three starts after November 28–30, with the prior issue one day earlier. The historical replay may use a gauge reading timestamped at least two hours before the start, no more than six hours old. Those are archived observations, not demonstrably available in real time. For the separate three late November starts require recorded arrival by forecast start. Use the same rule for the measurement age. No later record may initialize a prediction. No December 2026 gauge readings enter the monthly test. Require nonnegative continuous hourly fields, at least eight forecast days from the newer agency issue, at least seven from the older, and a full fourteen days of later measurements with at least 75% coverage each day.

Compare holding, unchanged CNRFC, a 24-hour join, the earlier change rule, the two-day volume projection and an alternative that fixes both endpoints of every day while moving only the interior. Add a third timing constraint that accepts only those interior changes which bring a prediction between the two estimates of the change and preserves volume. Use hourly samples throughout. Never credit the agency beyond the end of its issue. Retain the last value of each alternative through day fourteen. Compare the same eligible times on day one, the shared forecast, later days, after the agency stops and on the full fourteen days.

Separate seasons and the three received-start tests. Require a sample spanning at least ten stations in at least three seasons, lower median station root mean square error and pooled absolute error than both the one-day join and CNRFC over the shared span. For any timing change also beat the original change rule. Require at least two thirds of station wins against CNRFC and less than 5% median damage on day one and individual seasons versus the one-day join. Require no full-window loss to holding. Flag individual station losses greater than 10%, stations improved by less than 1% and any missing coverage. No adoption from a replay alone.

## Measured

Discharge in cubic metres per second at measured hourly times.

Original hourly agency archive, gauge observation clock and the archive arrival clock when available.

## Results

Of 168 archive requests, 158 passed the publication checks. Ten Feather–Yuba issues had modification times outside the allowed window. Across the original 210 station starts, 99 monthly and 36 recently received cases passed all source and observation requirements. Only winter and spring reached ten stations. The shared forecast windows supplied 22,492 monthly pairs and 8,208 recent pairs.

Monthly median flow error fell from 21.997 m³/s for agency guidance and 21.974 for the one-day join to 21.740 for the change rule and 21.485 for the daily projection. It improved nine of ten sites over guidance, five by less than 1%. The largest relative volume error was below 2.4 parts in ten quadrillion. The daily proposal gave 46.214 against 67.777 for holding over the full fourteen days.

In the three late-November tests with receipt times, the daily proposal won eleven sites against guidance but lost eleven against holding the latest reading. Its median error was 0.999 m³/s against 0.997 for guidance. Average absolute error was 9.802 compared with 5.536 for holding. Several stations were nearly tied.

Four San Joaquin gauges were present twice in each monthly forecast and so did not qualify under the original single-column rule. All 75 missing cases and the seasonal losses remain in the record.

## Physics

Pinning each calendar day at both ends avoids the volume jumps between the earlier two-day blocks. The timing adjustment redistributes an already predicted flow and cannot correct missing upstream water.

## Prediction

The seasonal requirement failed for every option. The shorter sample also illustrates why the number of stations won can disagree with the median error and with holding.

## Decision

Keep the operational flow unchanged. Test repeated provider columns for exact equivalence before attempting another comparison. Examine why holding steady won on the recently received starts.

## Limitations

The provider is an input to Sturgeon. A comparison here tests new procedures against the original guidance. It cannot replace a head-to-head test of the released model. A revised historical gauge record might differ from the earlier measurement.

## Reproduction

Follow README.md and verify the source clocks and receipt before using grade.py. Results include both monthly replays and the late-November subset with pre-start gauge receipts.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the operational flow unchanged. Test repeated provider columns for exact equivalence before attempting another comparison. Examine why holding steady won on the recently received starts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-seasons-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-seasons-20261231.json)
