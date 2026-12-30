# Availability of earlier Delta water

30 December 2026 UTC. **None of eight spring, summer and earlier starts had complete hydraulic support.** No temperature observations were opened and no extra solver trial was run. The question was whether an earlier reconstruction could be initialized without borrowing a future state or another year's schedule.

## Three different kinds of evidence

1. An **archived starting state** is required by the [season protocol](../delta_bed_heat_20261230/delta-bed-seasons.md). The two previously identified local development records begin July 22 and August 3, 2026. Even the July 15 trial needs its first warm-up state on July 8. [The existing reader](../assimilation/forecast_origin.py) needs an earlier record than that, exact time alignment, an unbroken run through July 29, boundary and storage states, network geometry and operating instructions. No private or reserved files were searched for this inventory.
2. A **study package** may define a new hydraulic reconstruction. It is different from a dated state. The configured [April 16 California input release](https://publish.data.ca.gov/dataset/dsm2-input-2026-04-16-historical-update) uses a historical study documented through December 2024 in the project's [DWR input receipt](../../../references.toml), entry dwr2026dsm2input. The [June 29 release](https://publish.data.ca.gov/dataset/dsm2-input-2026-06-29-historical-update) changes Middle River cross-sections and output locations. Its catalog does not document a hydrology extension to June 2026. The [July 9 release](https://publish.data.ca.gov/dataset/dsm2-input-2026-07-09-historical-update) explicitly removes data from hist.dss and modifies Whiskey Slough. The public catalog responded. Small ZIP directory requests returned HTTP 403 for all three. Their full archives, about 264, 264 and 795 MB respectively, were not downloaded. We cannot infer input dates from release labels.
3. **Gauge observations** provide part of the forcing. We checked 12 hydraulic feed roles and one gate-flow role from [the live configuration](../../../regions/sf-bay-delta/dsm2.toml). [USGS](https://api.waterdata.usgs.gov/docs/ogcapi/) discharge and [CDEC](https://cdec.water.ca.gov/) observations are retrospective retrievals. The paired archive includes provisional and qualified records. Days and reported times are checked in UTC, using fixed PST for the California record labels. Daily and hourly reporting do not establish full 15-minute profiles. Cadence checks include the start and end, so 21 days have 2,017 quarter-hours or 22 daily endpoints. The extra Freeport prefix provides the 25-hour mean with the required prior records. Identical adjacent values can be legitimate, especially at a dam or pump.

## Monthly coverage

These are potential input series with a value at every native tick, including qualified records. Missing counts refer to the original reporting rate. Each issue is at 08 UTC on the fifteenth, with seven preceding days and fourteen following days. A station can have complete reported times and still lack as-issued history.

| Month | Complete of 13 | Missing native observations |
| --- | ---: | --- |
| Dec 2025 | 9 | Freeport 7, Lisbon 36, Martinez 36 |
| Jan 2026 | 9 | Yolo Bypass 63, Lisbon 1,318, Martinez 17 |
| Feb 2026 | 8 | Yolo Bypass 271, Rock Slough 1, Lisbon 114, Martinez 112 |
| Mar 2026 | 9 | Yolo Bypass 225, Lisbon 67, Martinez 10 |
| Apr 2026 | 9 | Vernalis 5, Lisbon 9, Martinez 10 |
| May 2026 | 9 | Yolo Bypass 137, Lisbon 72, Martinez 73 |
| Jun 2026 | 8 | Cosumnes 498, Yolo Bypass 88, Lisbon 85, Martinez 140 |
| Jul 2026 | 10 | Freeport 7, Delta Cross Channel 32, Martinez 1 |

All 13 sources returned at least one record in the second pass. The same exact historical requests were repeated after the first pass showed unexpected empty arrays. Of 94 pairs, 53 initially empty arrays recovered and 41 remained identical. No records were spliced. Only the later snapshot is used for CDEC coverage. Pumps were requested individually as well as together. The second pass of the short October 2024 controls recovered all nine stations. The first control pass had returned a result only at Camanche. This is evidence of transient retrieval problems. It does not establish a gauge failure.

## Candidate sources and next step

- [NOAA Martinez-Amorco Pier](https://tidesandcurrents.noaa.gov/stationhome.html?id=9415102) supplied 5,041 of 5,041 six-minute levels for the June window, including 10 flagged records. Only 1,009 coincide with the 2,017 quarter-hours. The other 1,008 would require a tested resampling rule. Seven months had full six-minute coverage. December had only 3,198 observations. Verify datum, gauge location, phase, flags and errors against overlapping Martinez observations before adopting a fallback.
- The Bureau of Reclamation's [gate history](https://www.usbr.gov/mp/cvo/vungvari/Ccgates.pdf) lists four Delta Cross Channel changes within the June window. Confirm clock conventions and actual operation before replacing the inferred gate series. The [June Delta operations report](https://www.usbr.gov/mp/cvo/vungvari/deltaop0626.pdf) also lists Banks and Jones. These are useful checks on the daily totals, with distinct accounting columns. Neither source was used in the solver.
- The public USGS Delta Cross Channel discharge metadata end in September 2025. The three named Toe Drain sites in the local USGS inventory had no discharge series in the checked catalog. Neither absence licenses a zero flow.
- To reopen the test, obtain an independently timed start and operations archive, verify the network revision and dates, and recreate a complete dated driver set including gate actions, reservoir conditions, island withdrawals, drainage and initial channel levels and discharges. [The native driver](../../../python/fdmr_plugins/dsm2/driver.py) can use complete inputs to run Sturgeon without a DWR solver. Historical templates that repeat reference-year withdrawals or gate actions cannot meet this test. No model should be selected on a reconstructed period until the archived-state and six upstream heat-input checks, weather coverage and independent measurements in the parent protocol also pass.

## Offline reproduction

Use Python 3.11 or later and run from this folder. Public response bodies stay on the compute guest. The [manifest](receipts.json) records their public URLs, times and SHA-256 values. A new download can have different content even for the same URL. It cannot reproduce a transient empty response. New data require a new manifest. The [inventory](coverage.json) retains the exact coverage results, flags and repeated request counts.

```sh
python check_inventory.py
python inventory.py "$ARCHIVE" "$OUTPUT"
```

The second command requires the recorded response files. It reads no solver or observation store. Compare its output with coverage.json. A last modification after issue is a warning about data vintage. Neither a modification date nor a CDEC observation label proves first publication.
