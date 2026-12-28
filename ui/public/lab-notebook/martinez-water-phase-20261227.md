# Do the tide heights and inlet flows share a clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-water-phase-20261227.html) · Delta salinity · 2026-12-27 · completed

Sturgeon and DSM2 disagreed on direction at just two of 3,984 five-minute intervals. The shared boundary missed observed heights by 14.7 cm RMS.

## Question

Could a discrepancy in the tidal clock explain why measured sea conductivity reduces salt import?

## Method

Use only the November 19, 2026 12 UTC 332-hour own-water experiment and its seven-day warmup. Compare the exact same stage-boundary concentration location with the archived DSM2 hydraulic stage and endpoint flow. Inspect observed CDEC MRZ water height where present. Confirm channel 441, node 361, timestamp, sign and units from the HDF5 record and geometry before comparing. Include all attached ports or report the limitation if a check is not physically equivalent.

## Measured

Pair on native simultaneous times. Report bias, raw and demeaned RMSE, phase-correlation lags within ±3 hours on common masks, high/low changes and reversal counts. Compare time-integrated flood and ebb volumes with the solver as period or instantaneous series according to their definitions. Assess the preceding seven days, days 1–3 and second week separately. Quantify how the imposed stage and local concentration covary before and after issue.

## Results

Sturgeon and DSM2 disagreed on direction at just two of 3,984 five-minute intervals. The shared boundary missed observed heights by 14.7 cm RMS.

Both waters had 54 reversals. Their closest flow alignment was at zero lag. At 986 observed heights the forecast was on average 11.9 cm high.

## Physics

There is no large clock shift between solvers. Their shared stage input still has error.

## Prediction

The earlier seven days used the measurements as input. The following comparison can test that stage, not independently validate either current.

## Decision

Keep both clocks and investigate water-level bias separately.

## Limitations

Five-minute endpoint flows are interval means. No independent current record was verified. Height coverage was incomplete.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep both clocks and investigate water-level bias separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-water-phase-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-water-phase-20261227.json)
