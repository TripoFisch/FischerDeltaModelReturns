# Which freshwater signal can stand in for mean seaward flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-outflow-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The Freeport discharge tracks the Sacramento term within 0.44% on average. It misses net outflow by 30.74% of the mean index.

## Question

Does Sacramento flow at Freeport track the Delta’s net freshwater outflow closely enough for a tide–river interaction diagnostic?

## Method

Use only the four yearly California DWR Dayflow CSVs for water years 2021–24. Confirm labels, daily rows, units, negative values, support and annual continuity against the public documentation. Exclude 2025 by resource identity before retrieval. Exclude calendar dates outside 2021, 2023 and 2024 before any hydrologic score. Preserve original hashes outside the analysis. Report missing calendar support. If acquisition fails do not substitute daily climate reanalysis or a post-2024 product.

On the overlap use the six authorized pre-existing USGS 11447650 discharge extracts for 1 January–16 September 2024 only. Check site, native time scale, units and flags before any comparison. Use complete local Pacific days with at least 90 percent quarter-hour support. Check fixed Pacific standard days and local calendar days separately if timing convention permits. Compare aligned daily means and a three-day trailing mean, without fitting a lag. Also compare the reported Sacramento term in the DWR table if available. Report high- and low-flow differences at fixed quartiles of net outflow. No temporal or station correction selected from this diagnostic.

The net Delta outflow index is a water accounting estimate near Chipps Island. It omits tidal variation, fortnightly filling and draining, and barometric pressure. The annual publication does not document availability at past launches. Use this index only to bound a residual flux sensitivity. Never let it drive a forecast score as though it were an issued river prediction.

## Measured

Measure bias, absolute error, RMS and sign discrepancy in cubic metres per second. Keep signed values, outliers and all gaps visible. Require at least 60 complete days in both clock conventions before interpreting aggregate differences. Treat either proxy as uncertain. A discrepancy above 10 percent of mean absolute index on either clock rejects numerical interchangeability for the next diagnostic. That screening rule is a research tolerance, not field instrument uncertainty. No parameter fitting or promotion.

## Results

On 258 daily pairs in 2024, the mean absolute discrepancies were 3.75 m³/s against the Sacramento term and 268.38 m³/s against the full outflow index. A three-day average still missed by 268.43 m³/s on 256 pairs.

Freeport exceeded average outflow by 330 m³/s on the lowest quarter of days and fell 433 m³/s short on the highest quarter. Both clocks failed the 10% rule. The Dayflow mass identity held on all 1,004 eligible days.

## Physics

An inflow gauge cannot represent the full Delta water balance under the observed export and inflow regimes.

## Prediction

This was a historical accounting check. Later revisions and distinct measurement locations prevent an issue-time interpretation.

## Decision

Reject Freeport alone as the boundary for these outflow tests. Keep it as a check on the upstream term.

## Limitations

An upstream river gauge and a net flow estimate have different locations and physical meanings. Apparent agreement does not validate them as simultaneous measurements of the same cross section.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject Freeport alone as the boundary for these outflow tests. Keep it as a check on the upstream term.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-outflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-outflow-20261229.json)
