# What does NOAA’s archived Bay forecast actually cover?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-cycle-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Ten December 2024 forecast cycles support an archived SFBOFS comparison. The tide fit is closer at four of seven gauges.

## Question

Can we compare with an actual San Francisco Bay forecast on its own 48-hour horizon?

## Method

Both October 2024 directory styles were absent from the public NOAA bucket. Check the November and December directory listings for available station forecasts. Use the earliest available 09 UTC forecast in these two months to inspect schema, time units, location and station names only. Do not read levels, currents, residuals or target observations before registering the prediction tests.

For transfer, take the 09 UTC SFBOFS cycle on each day from November 1 through December 15, 2024 when posted. Retain missing files without substitution. Pair only its forecast values at exact hours 1 through 48 with forecasts initialized for the same cycle. Require documented station identity and an explicit spatial support check. Test demeaned tide shape on the common readings per station and cycle because a geoid-to-local-datum conversion may be unavailable. Never use the target mean as a level forecast. Require 40 paired hours per cycle. Station or role mismatches stay in the audit, without a competitor score.

## Measured

Log source identities and dates. If there are fewer than ten eligible cycles at three stations report the comparison as too sparse. If no matching cycle exists, stop with the audit. Compare the registered control and all transfer candidates. Do not choose a new candidate from the transfer scores. Report 48-hour and common first-day errors, with overlapping and non-overlapping starts, adverse effects and per-station changes.

## Results

October probes found no usable files. The November 1 to December 15 catalog contained 16 station forecasts at 09 UTC. Ten had enough prior gauge history. Nine supported all seven gauges for scoring.

For the first 48 hours the 56-constituent reconstruction has 7.04 cm average centered error against SFBOFS at 9.11 cm. At Port Chicago the respective errors are 8.51 and 8.03 cm. SFBOFS also wins at Richmond and Martinez.

Redwood City contributes a large share of the difference. Omitting Alameda leaves three wins out of six. Restricting to hours after forecast posting gives an average of 7.01 versus 9.13 cm.

## Physics

Each series uses its own mean over matched hours because forecast geoid and local gauge datums differ. This tests the swing of the tide.

## Prediction

The short December comparison cannot establish absolute levels, issue-time parity of revised gauge data, or performance outside the archive’s 48 hours.

## Decision

Preserve the matched comparisons and require more seasons before claiming a forecast advantage.

## Limitations

Simulation cutoffs match the cycle clock, with unverified first arrival of historical measurements. NOAA’s forecast file is cycle-specific. The Sturgeon candidate replays are not archived forecasts. A shape comparison cannot tell who predicted the absolute level better.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the matched comparisons and require more seasons before claiming a forecast advantage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-cycle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-cycle-20261229.json)
