# What timing and storage does a Delta farm drain actually need?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-island-pump-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

At Twitchell Island, using the last metered rate beat averages, repeating a four-reading cycle and two rain-routing alternatives. Four-reading averaging hid a peak volume discrepancy of 305,262 m³ on the first alignment.

## Question

How well can fixed or repeating schedules describe metered island drainage, and how large is the volume discrepancy if the discharge is averaged?

## Method

Use public drainage monitoring from Twitchell Island first. Look for calibrated or measured outfall volumes or rates in public USGS or state records through 2024, preferably subdaily and with paired water levels. Search a second Delta island if needed. Accept measured discharge from an identified pump or outlet and keep measurement method, flags and units. Reject model returns, electrical proxies without calibration, channel flows, and conductivity alone. Use the first complete available measurement year or all available shorter records. Never open protected dates.

Use the separately cached USGS OFR 97-350 tables at Twitchell as a dated meter control. The earlier study used only selected meter periods for scale, including March and April 1995. Treat them and all new results as development diagnostics. Reconcile east and west meter differences and totals, distinguish unread from zero, and test whether ignoring an auxiliary component can conserve the measured budget. Report seasonal and interannual support rather than infer an operating rule.

Contrast the observed time series with equal-rate redistribution of each complete fixed time block that preserves its volume exactly. For subdaily data use days. For weekly readings use consecutive groups of four valid meter intervals, with actual durations. For each block bound the required balancing volume by the range of cumulative inflow minus outflow, equivalent to a hypothetical store supplied at the block average. Report changes in absolute flow error, timing and storage burden, flag endpoint effects, and stress the result with meter accuracy where known. No filling gaps with dry periods.

After the base comparisons, use the three closest eligible historical precipitation station requests. Compare direct changes and two finite release patterns with persistence. Separate prior-day observations and hindsight. The source quality and rainfall protocols were registered before evaluating their respective controls.

## Measured

Check observation-order persistence of the last measured rate against a duration-weighted trailing-four average and a prior-period repeat benchmark when temporal support allows. For subdaily data repeat the previous day. For weekly meter readings use the fourth previous interval. Report common sample counts, duration-weighted absolute error, bias, and adverse results. Only past measured timestamps may inform a replay. Actual release dates are unknown. Do not score an issued forecast, fit a pump operation, transfer a farm withdrawal to a flood, or alter the running model.

Before evaluating a newly found metering series, pin any source-specific conversion, window and quality rules. Record searches, shortcomings and raw source digests. Keep raw files in a private cache. A spatial or predictive transfer requires an independently observed matching reach and a separate event.

## Results

Of 73 weekly rows, 66 intervals had defensible start and end dates. The two meters delivered 13,523.92 acre-feet over 496 days, averaging 0.389 m³/s. The east meter supplied 19.6% of the total, 27.6% in the winter grouping and 9.2% in warmer months. Ignoring that component would lose 3.27 million m³.

In 16 non-overlapping blocks, a uniform supply matched each total but required median balancing storage of 30,140 m³ at the reading times. The largest block needed 305,262 m³. Its two-percent perturbation cases ranged from 288,594 to 321,930 m³. Shifting block boundaries gave maxima between 237,480 and 368,176 m³. Pooling reduced the required amount in 12 of 16 blocks compared with separate stores.

On 62 matched targets over 461 days, the last interval gave a duration-weighted absolute error of 0.0849 m³/s. A four-interval mean gave 0.1435, repeating the fourth previous interval 0.2100, and smoothing one meter at a time 0.1176 and 0.1152. The last-rate result held after removing the five long intervals. Smoothing east helped in partial 1994 but lost in 1995.

The three modern USGS pump sites offered 24 water-quality series without direct discharge. A later study estimates outflow from electricity. We kept the measured Twitchell volumes separate. At the three nearby precipitation sites, one returned no data, one marked 365 days missing presumed zero and only Antioch supported a comparison. All 598 usable station-days matched after unit conversion.

Using the prior rainfall change as a half-area contribution increased error from 0.0793 to 0.1452 m³/s over 60 targets. In a separate 59-target dry-down test, spreading rainfall over seven days cut error from 0.1394 to 0.1055. A triangular release gave 0.1123 and holding the last rate won at 0.0803. A seven-day release with known target rain helped on 13 regular winter intervals, then lost on 35 warmer targets. It lost overall.

## Physics

Preserve parallel metered contributions and account for any timing change through an explicit volume budget. The data do not identify hydraulic links or physical storage limits.

## Prediction

The last reading remains the best full-sample timing benchmark tested. Actual issue-time availability and subdaily operations are unknown. No issued score changed.

## Decision

Retain the measurement and conservation tests only. No operating change or emergency transfer. Seek simultaneous levels, pump state and outflow measurements at another island.

## Limitations

These are retrospective readings with unknown publication delay and no within-interval pump schedule. The first reported volume lacks a start date. The last date in the extracted text conflicts with the heading and date order. Both were excluded from timing. The monthly table covers the same equipment.

The buffer represents a hypothetical constant supply constrained by future totals. Unknown irrigation, seepage, management and changing internal water levels prevent attribution to physical capacity. Twitchell land use has changed. The Antioch rain gauge is 15.4 km away and the current district area is only a scale.

March and April 1995 had been consulted in an earlier scale study. No emergency operation or independent forecast was validated and no protected periods were opened.

## Reproduction

Use the existing historical cache and a separate folder for public station metadata, the supplementary workbook and historical rain. The guide gives source links, cache instructions, units and exclusions.

Run verify.py offline. It checks all product digests, meter reconciliation, synthetic balancing storage, missing observations, pulse conservation, isolation of future inputs, independent rainfall units and error arithmetic.

## Record history

- 2026-12-30 · Registered the measurement, cross-pump, retrospective timing and storage tests before inspecting new source data. Prior history work supplied only an area scale and selected seasonal volumes.
- 2026-12-30 · Specified the ambiguous meter date and interval rules before calculating timed outcomes. After the base replay, registered the direct-rain comparison and quality exclusions, then finite storage alternatives after the direct response failed.
- 2026-12-30 · Completed the historical study and checked ten offline controls. Repeated the replay after adding independent precipitation unit checks and formatting. All numerical products matched. No pump setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-island-pump-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-island-pump-20261230.json)
