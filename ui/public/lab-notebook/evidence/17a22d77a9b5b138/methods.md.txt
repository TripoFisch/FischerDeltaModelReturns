# Station identity, sampling and forecast checks

## Why the original collection plan changed

The [initial protocol](design.md) assumed a separate hourly feed for each station. The frozen reader correctly stopped on a duration mismatch during the 2023 development run. Inspecting the [original collection script](../bay_thermal_source_20261229/collect_source.py) showed that FTA, FOW and GRL were event-mode queries all along. The earlier comparison kept their readings at exact hour boundaries. Therefore no 2024 or 2026 replacement requests were made. The [source correction](lineage.json) records the station periods, first seal and extra plan hash. The original check and acquisition scripts remain for reproducibility. The [corrected assembler](qs_lineage.py) reads the prior event archives without modifying them and verifies every original hourly slot and flag against the earlier arrays.

Only five new 2023 queries ran. Repeat downloads agreed exactly on 7,644 overlapping temperatures below Thermalito, 7,672 at the wildlife area and 7,636 at Gridley, including the extra hour for the clock check. Two other queries were empty. Keswick's event record ended in 2016 and Bend's in 2008. Gridley's separate hourly temperature period ended in 2007. Robinson Riffle is the only site here with overlapping separately reported hourly and event temperatures. Those can still be the same underlying instrument.

We preserve raw CDEC times. Summer days span 24 hours ending at 08 UTC in the original interpretation. Both sample modes must align on at least 500 values with no contradictory readings and lower absolute error at zero lag than at any 15-minute shift through two hours in either direction. We also apply the original quality flags and a one-hour shifted target clock separately. A gap-restored thermometer history at Robinson Riffle additionally requires the same match using only observations through launch. Forecast predictors are rechecked after erasing later temperatures. We leave the previously generated daily predictions unchanged.

## Limits of the recovered data

Two direct Robinson Riffle readings filled lone gaps in otherwise complete days across all three summers. Both were inside the previously estimated limits, but neither had a range narrow enough to pass the 0.1°C test. The rest of the 25 recovered temperatures occurred in incomplete days. That evidence falls short of the required 20 comparisons. Of 126 unreported readings across nine gauges during the June 2026 shared outage, 104 had invalid values and 22 lacked a matching row. Exact and neighboring event samples gave no support then. These records cannot distinguish a common collection problem from several concurrent failures.

The dense comparison requires seven complete 96-sample days before issue and all seven afterward, with the same launch readiness as before. The separate hourly restoration uses only direct top-of-hour observations. A daily comparison of 96 readings against its 24 regularly spaced samples uses exactly the same source. It measures aliasing within a day. A 15-minute profile can still miss faster changes.

## Model tests

The [prescribed candidates](selection.md) estimate daily highs while preserving the original water-temperature means. The [2023 selection](chosen.json) fixed the rising-trend rule before later dense results. The 2024 comparison had 801 forecast endpoints and 97 at day 14. The 2026 counts were 441 and 55. Corresponding distinct thermometer-date counts across all endpoints were 143 and 94. Gridley supplied 125 predictions in 2024 but only one in 2026. The five Sacramento thermometers lacked eligible dense series, so none of these four-station scores is an estimate for the whole watershed.

For [the Feather River study index](../bay_thermal_weeks_20261229/design.md) use only readings below Thermalito in May and June. The 2024 complete-week test yielded seven warm predictions to verify on one measured week. The chosen forecaster got two right and missed five. In 2026 there were four true warnings and three correct cooler calls covering five measured dates. Both primary samples were too sparse to assess a whole warning sequence. Other sites' time above 20°C is only a comparison of sampling frequency.

[Development measurements](measured-2023.json) · [2024 station results](measured-2024.json) · [2026 station results](measured-2026.json)
