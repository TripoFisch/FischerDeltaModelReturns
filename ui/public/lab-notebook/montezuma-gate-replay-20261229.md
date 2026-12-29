# What changed when two Montezuma gate breakdowns and the real season were replayed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-replay-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Replaying the recorded seasonal openings reduced the mean marsh conductivity error by 12%. The improvement came at a cost in Collinsville and at National Steel during November. Correcting only the two brief breakdowns did little for salt.

## Question

Would the measured gate availability or the seasonal control mode explain more of the missed marsh exchange and Collinsville salinity?

## Method

Compare the untouched five-minute solver to the logged outages alone, corrected mode alone and all three real gates. Test holding the most recent status separately and the scheduled August end if that fails. Keep pre-issue water and tracer identical.

## Measured

Audit channel 512 exchange, supported National Steel discharge and marsh and Delta salt against measurements. Use common times and masks with earlier DSM2 and last-reading comparisons.

## Results

Across the two August breakdowns, reducing radial width only during the failures lowered National Steel discharge RMSE from 43.47 to 39.86 and 62.40 to 60.67 m³/s. Net modeled exchange into the marsh over the whole August run fell from 51.47 to 49.87 million m³. Only 3 of 17 original marsh station-starts gained on salt. The other 14 tied.

Using actual seasonal operation with the original two-thirds effective opening reduced six-start National Steel flow RMSE from 78.52 to 68.48 m³/s. The mean of the 17 marsh conductivity errors fell from 1,402 to 1,237 µS/cm. Ten improved. With all functioning gates fully available the means were 70.74 m³/s and 1,272 µS/cm. Daylight adjustment to the operation ledger left both decisions unchanged.

Across all 233 measured station-starts, the seasonal replay cut mean RMSE from 433.93 to 426.67 µS/cm. Collinsville rose from 1,399 to 1,442 µS/cm and Sherman Island from 779 to 789. On November 2 the National Steel conductivity error rose by 26.6% and Collinsville by 19.3%.

On 21 common comparisons with DSM2 QUAL, the original mean error was 853.08 µS/cm against 859.41 for DSM2. Using the seasonal log raised Sturgeon to 866.68 while preserving 14 wins. Holding the last conductivity reading beat both Sturgeon variants on most of the broader supported record. Both won 96 of 231.

Holding the last reported gate setting increased regional error to 444.95 µS/cm. Using the planned 60-day summer duration instead yielded 444.79 on both workbook clocks. National Steel flow error was 76.61 and 79.59 m³/s, respectively. Both scenarios won 13 of 21 DSM2 comparisons. Neither passed the safeguards.

## Physics

Gate timing controls how much water comes into the marsh. Isolated mechanical outages have a measurable short-lived effect. Seasonal mode has the larger effect on the salt supply. The effective flow area of a working panel remains uncertain.

## Prediction

The seasonal log used future operating events in historical boundary replays. Correcting its summer clock made little difference. The separate control using conditions known at issue could not preserve the broad results.

## Decision

Keep the earlier settings. Carry the verified clocks and documented openings into further research. Retain the original CSV comparison for audit only and use checked-water and checked-verdicts for hydraulic conclusions.

## Limitations

The log was consulted before registration. The measured schedule is hindsight. Live notification times are unknown. No independent holdout or protected reserve.

## Reproduction

Follow operations.md, replay-guide.md and recheck-guide.md in order. Keep the issued gate setting separate from persistence of measured conductivity.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all six matched dates and the scheduled fallback. Used corrected summer hydraulic observations for the decision. Retained the earlier CSV calculation and separated the two persistence labels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-replay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-replay-20261229.json)
