# Could a change in the weather grid mimic a change in the water?

Do the forecast temperature changes around day ten survive a common forecast cadence?

## Design

At each supported Alviso issue compare the 240 to 246 hour change in bilinear air temperature with all other available six-hour changes at that clock time. Report day means of native and common six-hour products and mean absolute discrepancy from the nearest grid cell. Keep the actual resolution change from 0.25 to 0.5 degrees visible.

Repeat the heat comparison on the subset of forecast leads divisible by six hours, and compare with the local and nearest-grid controls. Include the forecast period before and after the switch. Do not use the observed temperatures to modify the weather fields, or interpolate actual meteorological observations.

## Evidence and decision

If no improvement survives both grids and cadence or a late gain appears only at the switch, retain the weather comparison as unresolved. Verify all UTC and lead labels before making this comparison.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

Subsampling tests a change in output interval. It cannot recreate an earlier fine-grid forecast past day ten or remove the effects of model resolution.
