# Does a repeated timestamp collapse distinct physical measurements?

Registered December 29, 2026 UTC before evaluating this experiment.

The channel store uses agency, station and time as the unique key. Do multiple measurement rows at one visit or timestamp overwrite one another?

Replay each bounded archive with the existing USGS adapter and an in-memory Store using only a cached response client. Compare forward and reverse row order. Preserve field visit identity, measurement number, time and counts. Distinguish identical values and conflicts in flow, width, area and velocity. Keep a second analysis on unique visit and time rows. Do not treat a side-channel discharge as the total river.

Require order-invariant clean records before treating a visit as unambiguous. Retain overwritten and unsupported cases. No edits to the source cache, adapter or production database.

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.
