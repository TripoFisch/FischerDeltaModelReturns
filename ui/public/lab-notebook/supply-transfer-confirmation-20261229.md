# Is the old salt discrepancy still present just before issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-confirmation-20261229.html) · Delta salt supply · 2026-12-29 · completed

At the six outside withheld gauges, checking both donors again just before issue helped in seven of eight changed periods. It did not stop the Liberty Island failure.

## Question

Is the old salt discrepancy still present just before issue?

## Method

Reset the spatial attenuation to one. Require the earlier signed error to appear again at both donors in their independent 25-hour windows ending at the current issue. Use the archived point operator, sample coverage rule of at least 20 observed hours and maximum three-hour gap, and the measured-minus-modeled sign reversed for comparison with the earlier forecast error. No held or target readings. Retain the smallest shared magnitude over both new donors and the four earlier mean errors. Skip missing or conflicting pairs. Compare the same rule with the unchanged reports, including all untouched records.

## Measured

Agreement between donor and receiving sites across all prior regional and independent-location screens and the published December support.

## Results

Of 233 regional station periods, 55 changed and 40 improved. Mean error fell from 433.93 to 427.18 µS/cm. Median error rose from 134.35 to 134.75. Holding wins rose from 96 to 97 of 231. The last-day mean fell from 434.73 to 425.10.

The six outside withheld gauges improved in seven of eight changed periods. Across all 36 the mean fell from 1,067.03 to 1,041.84 µS/cm. Sturgeon beat QUAL on 16 of 21 aligned records instead of 14, moving from 853.08 to 815.22 µS/cm against 859.41.

Fourteen whole periods exceeded 5% harm. There were 108 such regional lead checks plus three on QUAL masks. The November 2 last day at Liberty Island still rose from 10.49 to 130.54 µS/cm.

The December challenge reused November 19 as the last available prelaunch check. It therefore repeated the two original supported corrections. The first ten starts moved from 830.45 to 828.51 µS/cm, but the 17.8% short-lead Hood loss remained.

## Physics

Recent agreement confirms the sign at two donors. It cannot identify the source fraction reaching a third branch. Sensor sample times may precede actual delivery.

## Prediction

The outside held gain is useful for diagnosing the source. The overall median and local losses prevent acceptance.

## Decision

Reject prelaunch donor agreement as sufficient evidence for transferring an adjustment. Leave all existing operational estimates unchanged.

## Limitations

This is a station correction diagnostic on reused histories. The prelaunch estimate uses gauge timestamps rather than receipt times. The December challenge carries older November metadata and has already been inspected.

## Reproduction

Run python -B supply.py freeze and python -B supply.py neighbors first. Then python -B transit.py confirmation, python -B supply.py confirmation. Repeat the December transfer with python -B december.py motion.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all branch checks and the December comparison. The December group selector was corrected before the new group was read. All earlier December outputs reproduced exactly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-confirmation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-confirmation-20261229.json)
