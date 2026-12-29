# Which freshwater signal can stand in for mean seaward flow?

Does Sacramento flow at Freeport track the Delta’s net freshwater outflow closely enough for a tide–river interaction diagnostic?

## Design

Use only the four yearly California DWR Dayflow CSVs for water years 2021–24. Confirm labels, daily rows, units, negative values, support and annual continuity against the public documentation. Exclude 2025 by resource identity before retrieval. Exclude calendar dates outside 2021, 2023 and 2024 before any hydrologic score. Preserve original hashes outside the analysis. Report missing calendar support. If acquisition fails do not substitute daily climate reanalysis or a post-2024 product.

On the overlap use the six authorized pre-existing USGS 11447650 discharge extracts for 1 January–16 September 2024 only. Check site, native time scale, units and flags before any comparison. Use complete local Pacific days with at least 90 percent quarter-hour support. Check fixed Pacific standard days and local calendar days separately if timing convention permits. Compare aligned daily means and a three-day trailing mean, without fitting a lag. Also compare the reported Sacramento term in the DWR table if available. Report high- and low-flow differences at fixed quartiles of net outflow. No temporal or station correction selected from this diagnostic.

The net Delta outflow index is a water accounting estimate near Chipps Island. It omits tidal variation, fortnightly filling and draining, and barometric pressure. The annual publication does not document availability at past launches. Use this index only to bound a residual flux sensitivity. Never let it drive a forecast score as though it were an issued river prediction.

## Evidence and decision

Measure bias, absolute error, RMS and sign discrepancy in cubic metres per second. Keep signed values, outliers and all gaps visible. Require at least 60 complete days in both clock conventions before interpreting aggregate differences. Treat either proxy as uncertain. A discrepancy above 10 percent of mean absolute index on either clock rejects numerical interchangeability for the next diagnostic. That screening rule is a research tolerance, not field instrument uncertainty. No parameter fitting or promotion.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. For river diagnostics only, allow California DWR Dayflow water-year files 2021 through 2024 filtered to calendar dates in 2021, 2023 and 2024. Exclude any water-year 2025 file, even when the UTC forecast starts in 2024. The already staged 2024 Freeport USGS discharge from 1 January through 16 September is a separate diagnostic. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

An upstream river gauge and a net flow estimate have different locations and physical meanings. Apparent agreement does not validate them as simultaneous measurements of the same cross section.
