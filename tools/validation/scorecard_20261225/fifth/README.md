# Salt transport and Hurricane Sandy · 25 December 2026

Rotterdam and Benicia passed every required comparison with their original controls, including four periods set aside before downloading the observations. Both become the preferred historical salt replays. Sandy stays on hold. The scorecard now has 18 green, 8 amber and 0 red rows. Live forecasts are unchanged.

## Decisions

| Scorecard row | Evidence | Decision |
| --- | --- | --- |
| Amber · Rotterdam | 36 of 36 errors fell. January 2025 improved at all three depths. | Use the harbour model for historical chloride. The combined row stays amber because Lake 658 whitefish recovery remains unresolved. |
| Amber · Benicia | 24 of 24 errors fell, including both sensors and their difference over the last five flood days. | Use the new mixing rule in historical replays. Port Chicago tide timing remains open. |
| Amber · Hurricane Sandy | A finer coastal grid put the Keansburg peak six minutes early and 25 cm low. A wave sensitivity test missed at the other sites or dates. | Retain the previous storm benchmark. The continuous observations still have a gap at the peak. |

The [protocol](protocol.md) and [two selections](finalists.md) preceded the new holdout runs. Each salt table gives the root mean square error in the order original control / previous experimental method / new method. Smaller is better. The last column compares lower minus upper readings taken at the same time. The count is the number of complete profiles. Each sensor also uses its other matched readings. The totals count comparisons, including correlated errors and an overlapping flood subset. They do not count independent events.

## Rotterdam · Freshwater and salt intrusion

The chloride replay used a single salt reservoir where the regional hydraulics include the Botlek and city harbours. The new version connects the two basins to the channel and gives their 10.70 km² of mapped storage a changing water level. Each exchanges water and salt as the tide turns. The areas and beds come from the regional inventory. The equivalent square shapes approximate the internal harbour channels.

Extending the main channel's initial 14 PSU bottom layer into both basins released an artificial pulse of salt. Starting just the new basins at the upstream freshwater concentration preserved the main channel's initial wedge. Starting the entire channel fresh instead raised January upper error to 278 mg/L. The selected method retains the previous 220 m²/s dispersion, the measured Oude Maas branch stage, and the preceding tidal minimum at Brienenoord as a freshwater proxy. The two-day warm-up and all three evaluation depths at Lekhaven are unchanged.

| Start of ten-day run | Profiles | Upper mg/L | Middle mg/L | Lower mg/L | Difference mg/L |
| --- | --- | --- | --- | --- | --- |
| 16 Sep 2022 | 1,152 | 1,781 / 1,438 / 954 | 1,820 / 1,494 / 982 | 2,069 / 1,773 / 1,249 | 1,294 / 639 / 648 |
| 1 Oct 2022 | 1,143 | 972 / 752 / 544 | 1,031 / 818 / 581 | 1,186 / 953 / 677 | 433 / 402 / 384 |
| 15 Dec 2023 · Pia | 1,152 | 40 / 36 / 35 | 45 / 37 / 39 | 55 / 40 / 41 | 27 / 10 / 15 |
| 1 Sep 2024 | 1,152 | 1,855 / 1,440 / 1,226 | 2,211 / 1,517 / 1,282 | 2,461 / 1,913 / 1,731 | 1,382 / 873 / 871 |
| 1 Jan 2025 | 1,152 | 207 / 226 / 167 | 303 / 294 / 202 | 396 / 334 / 228 | 352 / 146 / 151 |
| 5 Jul 2025 | 1,152 | 2,414 / 1,474 / 1,066 | 2,537 / 1,566 / 1,072 | 2,740 / 1,876 / 1,364 | 1,301 / 1,033 / 989 |
| 24 Nov 2026 | 1,151 | 815 / 667 / 620 | 943 / 774 / 721 | 1,229 / 918 / 951 | 554 / 478 / 483 |
| 1 Jan 2024 · new | 1,152 | 50 / 8 / 23 | 55 / 10 / 26 | 59 / 13 / 26 | 19 / 7 / 5 |
| 1 Aug 2025 · new | 1,136 | 938 / 764 / 658 | 1,017 / 826 / 708 | 1,280 / 1,094 / 950 | 907 / 443 / 440 |

The new model beat the previous dispersion trial in 26 of 36 comparisons. January 2025 mean upper chloride rose from 99 to 177 mg/L against 224 measured. The first day's measured upper peak was 1,718 mg/L. The old trial reached 531 and the new method reached 1,162. On January 7 the model still missed the renewed intrusion. In the August 2025 holdout the mean vertical difference was 54 mg/L against 317 measured. The old trial had smaller sensor errors in January 2024. The new result supports a historical comparison with measured boundaries. Short intrusion peaks and the vertical salt gradient still need work.

Three 2022 starts lacked adequate mouth chloride on July 24, August 12 and September 4. June had only 1,025 complete profiles out of 1,152. None count as passes. As in the [previous review](../fourth/README.md), isolated inlet gaps use neighbouring tides. In November 2026, 608 of 1,441 side-branch chloride slots used the upstream proxy. Water and salt balances closed to better than 3 parts in 10¹⁵. The biology of Lake 658 was outside these tests.

## Benicia · Late flood flushing

In the old shoal exchange each step conserved salt against that step's water volume. Changing the volume between steps without accounting for salt in the added or removed water changed the inventory. The new exchange uses a fixed reference volume for stored salt. Rising and falling water still drive the exchanged volume. The vertical mixing calculation starts with the bed and middle layer. When a fresh surface overlies salty bottom water, the density difference across the full column now limits mixing at the upper interface.

We ran the full Bay network with the surveyed channel sections, [USGS sensor elevations](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/), four days of warm-up and 14 days of scoring. Local conductivity was used only to evaluate the model. The original control is the full-volume reference. The previous mixing trial and the new column calculation use the same surveyed sections. Units are µS/cm.

| Scored period | Profiles | Upper | Lower | Difference |
| --- | --- | --- | --- | --- |
| 1–14 Feb 2024 · flood | 1,344 | 7,375 / 6,448 / 7,318 | 12,838 / 10,307 / 9,551 | 13,928 / 6,657 / 5,131 |
| 10–14 Feb 2024 · subset | 480 | 1,327 / 2,845 / 989 | 19,468 / 11,398 / 3,581 | 19,640 / 8,843 / 3,075 |
| 23 Nov–6 Dec 2026 | 1,339 | 11,214 / 3,018 / 5,644 | 10,701 / 6,150 / 8,370 | 6,731 / 4,808 / 3,623 |
| 5–18 Apr 2025 | 1,342 | 11,998 / 7,742 / 10,145 | 27,484 / 15,263 / 17,815 | 24,939 / 9,040 / 9,676 |
| 5–18 Jul 2025 | 1,276 | 8,583 / 3,120 / 4,162 | 7,941 / 6,330 / 7,706 | 8,382 / 5,838 / 4,797 |
| 9–22 Jan 2025 | 1,344 | 18,068 / 7,437 / 9,717 | 14,497 / 11,613 / 14,353 | 10,278 / 6,053 / 6,134 |
| 5–18 Oct 2024 · new | 1,342 | 9,562 / 4,621 / 7,700 | 10,168 / 7,168 / 9,471 | 7,109 / 4,046 / 3,203 |
| 5–18 Feb 2025 · new | 1,344 | 4,247 / 2,607 / 3,806 | 23,826 / 4,945 / 6,632 | 23,395 / 3,017 / 3,444 |

The selected method beat the previous mixing trial in 8 of 24 comparisons. That trial often matched seasonal conductivity more closely, including both sensors in both new periods, but its late-flood upper error exceeded the control. Keeping the previous vertical rule and changing shoal inventory alone gave 2,891 µS/cm late upper error. Restricting added mixing to the bed improved the flood and raised the summer lower error to 8,719. The column rule passed both, although summer and winter lower improvements were small.

During the last five flood days mean upper conductivity reached 954 against 921 measured. Mean lower conductivity was still high at 1,927 against 1,542. On February 14 the upper daily average fell from 6,551 in the previous mixing trial to 1,227 against 1,305 measured. The lower daily average fell from 24,594 to 5,585, still well above the observed 2,156. Each run tested 8,640 shoal exchanges. Relative exchange, mixing and remapping residuals were below 2 parts in 10¹⁵. Those are local conservation checks. Port Chicago’s earlier elevation correction stays in place and the remaining tide timing error is a separate question.

## Hurricane Sandy · Keansburg peak

The earlier Keansburg comparison relied on a fairway node. We solved the depth-integrated local inertia equations across Raritan Bay on a staggered grid using [GMRT bathymetry](https://www.gmrt.org/services/GridServer?minlongitude=-74.31&maxlongitude=-73.97&minlatitude=40.385&maxlatitude=40.61&format=geotiff&resolution=high&layer=topo), Robbins Reef winds and the same reconstructed [Sandy Hook boundary](https://tidesandcurrents.noaa.gov/publications/NOAA_Technical_Report_NOS_COOPS_067a.pdf#page=206). Sandy Hook stopped reporting at 23:36 UTC. The reconstruction uses the last hour’s rise and the surveyed high-water mark. No interior observation sets a boundary or shifts the clock.

The [USGS Keansburg peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) was 4.206 m at 00:54 UTC on 30 October 2012. The six-minute record lacks the crest. Its 201 available samples out of 421 cannot verify the rising and falling crossings. The table compares the peak separately and uses 210 paired observations at South Amboy. Positive errors mean high or late.

| Method | Keansburg height error | Time error | South Amboy height error | Time error |
| --- | --- | --- | --- | --- |
| Previous wind replay | −50.6 cm | −24 min | −9.2 cm | +6 min |
| 372 m grid | −26.5 cm | −6 min | +32.7 cm | 0 min |
| 233 m grid | −24.9 cm | −6 min | +34.6 cm | 0 min |
| 372 m grid, permanent water | −27.3 cm | −6 min | +32.7 cm | 0 min |
| With low land able to flood | −28.1 cm | −12 min | +30.5 cm | +6 min |
| Offshore wave sensitivity only | +7.1 cm | −6 min | +66.8 cm | 0 min |

The nearest 372 m grid cell was 628 m from the gauge with a mean depth of only 0.47 m. It had less than 5 cm of water at 527 of 1,441 December 2022 samples and 464 of 1,921 January 2024 samples. Using a cell 1.37 km away with at least 2 m reference depth removed the drying artefact. It also moved the comparison offshore. It cannot describe flooding at the instrument.

| Keansburg paired RMSE | December 2022 | January 2024 |
| --- | --- | --- |
| Previous wind replay | 5.65 cm | 5.56 cm |
| Nearest grid cell | 30.76 cm | 20.9 cm |
| Permanently submerged grid cell | 7.30 cm | 6.75 cm |
| Wind response from paired calm and windy runs | 5.46 cm | 5.62 cm |
| Offshore wave sensitivity only | 9.83 cm | 10.72 cm |

A [published Sandy simulation](https://journals.ametsoc.org/view/journals/atot/34/7/jtech-d-17-0005.1.xml) estimated maximum wave setup at the Battery and Sandy Hook near 3.5% of offshore wave height. Applying that fraction of [buoy 44065](https://www.ndbc.noaa.gov/station_page.php?station=44065) wave heights everywhere was a sensitivity test only. Shelter varies and the measured inlet can already contain wave setup. The calculation exceeded the later peaks by 22.9 and 21.7 cm. This rules out that shortcut.

No solution met the full set of tests. Each needs a peak within 10 cm and 15 minutes, both 20 cm crossings within 30 minutes, adequate observations and lower paired error than the uncorrected replay. The most useful next evidence would be an independent continuous trace near Keansburg and surveyed nearshore topography for local wave breaking and inundation.

## Reproduce the comparisons

- The [decisions](evidence/decisions.json) compare each salt replay with the original controls in the [previous review](../fourth/README.md). The [results](evidence/) include failed trials and the two new periods for each salt model. The archived station clocks record counts, means and time hashes. The gate checks rebuild the decisions without running the solver. From this folder run `python verify_fifth.py` with FDMR_RESULTS unset.
- Extract the five archives identified by [input hashes](inputs.json) to the same checks-data folder. The new files cover [Rijkswaterstaat](https://waterinfo.rws.nl/), [USGS](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous), [NOAA tides](https://api.tidesandcurrents.noaa.gov/api/prod/), GMRT and [NDBC standard meteorological archives](https://www.ndbc.noaa.gov/data/historical/stdmet/). The external.py collector and the four dates are in this folder. Fresh downloads may change.
- Use the project Python environment and the previous survey dependencies, native fdmr_py, NumPy, SciPy, tifffile and Node.js. Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh absolute output directory. Run `python run_fifth.py` from this folder. Select individual groups with rotterdam, benicia, holdouts or sandy. FDMR_JOBS sets parallel workers. The original seven Dutch and five Bay controls come from the previous review. The new periods run both controls and the selected method.
- Run `python run_fifth.py preferred rotterdam jan25` or `python run_fifth.py preferred benicia flood` for individual historical replays. The accepted period keys are in benchmark.py and verify_fifth.py. Run `python run_fifth.py daily` to reproduce the daily means, maxima and errors for January 2025 and the February 2024 flood. The January bins are the original ten-minute scoring intervals ending at midnight in the fixed UTC+1 clock. Bay days use UTC. Run `python run_fifth.py test` against the complete evidence set. A full comparison should reproduce decisions.json.
