# Can six dated GFS runs supply the Delta heat balance?

Can a compact extraction provide actual GFS forecasts at the central Delta weather cell across the open issues?

Use the fixed GFS runs selected by the availability test. Request the single-run archive from Open-Meteo for GFS global only. Require matching cycle, pre-origin NOAA source support and explicit units. Use the geographic centre of MTR 116,114 and the nearest GFS grid location with elevation correction disabled. Independently request small byte ranges from the same NOAA GRIB2 runs to verify provenance at an early and late lead. Reject stitched or analysis streams. If the extraction service cannot supply or corroborate a field, evaluate direct NOAA messages on a smaller fixed schedule with the exact field metadata.

Report location, cadence, units, missing support, collection timestamps, source clock, issue and validity for air temperature, dew point, surface wind and total cloud. Check each against a raw message where feasible. Prefer six-hourly or better. Pressure stays separate. Check air temperature agreement within 0.3 degree Celsius after rounding. Flag derived fields and unverified transformations separately.

Use no observations when choosing a model, fetching a forecast or checking its publication. Keep extraction and verification separate. Preserve disqualified fields. Restrict direct source checks to compact public byte ranges. No changes to production or model defaults.

Retrospective diagnostic on the private compute guest. Only previously studied forecast issues, no protected dates, no new production inputs or releases. Register before results and retain the failed controls. Use public records only and preserve URLs, hashes, dates, sampling rules and limitations, without archiving raw observations in the repository.
