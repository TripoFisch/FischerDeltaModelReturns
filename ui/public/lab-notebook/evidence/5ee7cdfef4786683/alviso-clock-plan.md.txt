# How reliable is the meter support at the A8 mouth?

Can a public 15-minute agency record support a head, transport or water-quality comparison after accounting for sensor clocks, flags and gaps?

## Design

Use only the local USGS station archive just registered. For both July–August windows verify series identity, coordinates, unit and timezone on each record. Inventory time offsets without looking at 2017 magnitudes before the model freeze. Treat a missing discharge parameter as unavailable. Do not convert specific conductance to salinity unless independently established. Treat concentration, depth and elevation as distinct variables.

Use unique, approved, unqualified records within 90 s of their nominal 15 minute UTC bins. Prefer exact timestamps for sensitivity checks, retain the raw offset distribution and report nearby alternative support within half a sample (450 s) separately. Track conflicting or repeated times. Keep flagged estimates and provisional readings in an inclusive sensitivity. No interpolation. Count the longest unsupported interval in each 14 day block.

To test sensitivity to isolated instrument faults, flag readings at least six robust scales away from the midpoint of their two valid neighbors if those neighbors agree within two scales. Estimate a common scale for each variable and site from first-period second differences and the implied source resolution. Require a minimum scale of one source reporting increment. Repeat after excluding the flags on the same model comparisons. Preserve all unflagged and flagged counts. Large but persistent changes are not suspect by that rule.

## Evidence and decision

Require at least 80% approved clean coverage in the relevant 14-day interval for primary scoring. A sampled clock outside tolerance, a second unidentifiable time series, a conflicting unit or no supported flow excludes that comparison. Report only the weaker use when primary support is missing.

## Calendar and protection

Sturgeon 2.1.3. Use the isolated local Proxmox guest, one CPU and 3 GiB. Read only public historical 2016–17 measurements and agency documents in this study. Remote data collection is limited to 12 scoped HTTPS calls to USGS within 10:55–11:25 UTC on 29 December 2026, separated by at least 8 seconds, stopping on any quota indication, and at most one public USGS synthesis report. Numeric processing is offline. Keep originals private, and never use 2025, C97, protected data, operational state, website or production resources.

## Limits

A flagged isolated jump may be real. Neither the filter nor variations in the sampling clock estimate field precision or correct a physical discharge rating. No record is modified.
