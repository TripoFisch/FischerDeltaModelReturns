# The Columbia River estuary: data inventory and design (#194)

The model's third region: the Columbia's estuary and tidal river, from Bonneville Dam and Willamette Falls to the bar. The owner chose it on 1 Dec 2026 because it behaves unlike the other two. Its tide is strong (a diurnal range of 2.6 m at Astoria) and its river is large (5,500 m³/s a year on average, over 10,000 m³/s in the freshet). Its salt swings between a wedge and a partly mixed estuary with the spring-neap cycle and the river's flow. So it tests the model as a general one: each region is the others' held-out check.

This page holds the data inventory, the region's design, how it was built and checked (`regions/columbia/`), and what is left (section 3). The region is live since 2 Dec 2026: in the runner's cycles (hourly at :35, nightly at 09:35 UTC) and at https://tripofisch.com/sturgeon/columbia/. Every fact below was read on 30 Nov 2026 (Pacific time; about 06:00-08:00 UTC on 1 Dec 2026) unless another date is given. The full notes, with every URL queried, are in the session notes `194-columbia-*.md`.

## 1. Data inventory

### NOAA's operational model: CREOFS is retired; SSCOFS replaced it

- **CREOFS** is gone. NOAA's Service Change Notice 24-77 (ref:noaa_scn24_77) started SSCOFS on or about 9 Sep 2024 and decommissioned the SELFE-based CREOFS.
  - CREOFS's info page now carries only the retirement notice.
  - Its last cycle on the open-data bucket is 16 Sep 2024 15z.
  - Its files stay there as an archive, Oct 2023 to Sep 2024: `creofs/netcdf/YYYYMM/nos.creofs.fields.{n|f}HHH.YYYYMMDD.tCCz.nc` and `nos.creofs.stations.{nowcast|forecast}...`.
  - Its grid had 74,061 nodes and 142,684 triangles (`OFS_Grid_Datum/creofs.2dm`). It ran 4 cycles a day with 48-hour forecasts.
- **SSCOFS**, the Salish Sea and Columbia River Operational Forecast System (ref:noaa_sscofs), is live.

| | SSCOFS |
|---|---|
| Model | FVCOM 4.4.7 (nosofs v3.6.18): the same family as the Bay's SFBOFS, which `fdmr_plugins.fvcom` already reads |
| Grid | 239,734 nodes, 433,410 elements, 10 sigma layers; 100-200 m in the Columbia; lon -129.51 to -121.959, lat 44.39 to 52.11. Its Columbia reaches Bonneville Dam (its last nodes at 45.635 N, -121.959) |
| Runs | 4 cycles a day (03, 09, 15, 21 UTC); nowcast n000-n006 and forecast f000-f072 (72 hours), fields hourly, stations every 6 minutes |
| Outputs | Fields: level, currents, temperature, salinity, wind, pressure, heat fluxes, wet/dry masks. A `regulargrid` product (1519 × 1553 points, 37 levels). A stations file of 320 stations, about 40 on the Columbia from below Bonneville to the North Jetty |
| Forcing | Ocean: G-RTOFS level, temperature and salinity, with ADCIRC's ENPAC2015 tides. Weather: RRFS (its 30 Nov 2026 21z log). Rivers: 19 gauges, among them the Columbia at Vancouver (USGS 14144700, put in just below Bonneville), the Willamette at Portland (14211720), the Lewis (14220500) and the Cowlitz (14243000); river salinity 0.005 |
| Where | `s3://noaa-nos-ofs-pds/sscofs/netcdf/YYYY/MM/DD/sscofs.tCCz.YYYYMMDD.fields.fHHH.nc` (and `.fields.nHHH`, `.regulargrid.*`, `.stations.{forecast,nowcast}.nc`). NOMADS `nosofs/prod/sscofs.YYYYMMDD/`, and its 30-day mirror `s3://noaa-ofs-pds`. CO-OPS THREDDS/OPeNDAP keeps 31 days. NCEI keeps the nowcasts and station files for 5 years and more |
| Sizes | Fields 210.5 MB a file (80 a cycle); regulargrid 1.68 GB a file; stations.forecast 49.4 MB, stations.nowcast 4.2 MB |
| Latency | About 1 h 47 min after the cycle hour on NOMADS, 1 h 50 min on its mirror, 3 h 25 min on noaa-nos-ofs-pds |
| Kept | Forecast fields about 60 days on the CO-OPS bucket; nowcasts and stations about 2 years |
| Terms | NOAA Open Data Dissemination: "open to the public and can be used as desired" (AWS registry). No explicit CO-OPS public-domain statement was found |

A whole SSCOFS fields file is 210 MB a forecast hour, about 15 GB a cycle. The Bay's SFBOFS reader fetches whole files. So SSCOFS's Columbia fields must be read by byte ranges (the nodes below 46.4 N and east of -124.3) or through OPeNDAP; that waits (section 3). Its stations file is read now, each nowcast fetched whole (4.2 MB), for the levels at four stations alone (`fdmr_adapters.noaa_ofs_stations`; section 2, "Gauges and validation stations").

- **Its stations' datum is not stated.** The file names its level "sea_surface_height_above_geoid" and gives no datum. Over the nowcast of 29 Nov 2026 21z to 30 Nov 03z, SSCOFS's level less CO-OPS's measured level on NAVD88 was -0.92 m at Cape Disappointment, -1.04 m at Astoria, -0.97 m at Skamokawa and -1.02 m at St Helens: a steady offset of about a metre, not the river's own MSL (on MSL the differences ran from 0.25 to 1.28 m). So the check sets SSCOFS beside the readings with each series' own mean taken off, and reports its mean offset apart.

### NOAA CO-OPS tide stations

Nine are live in the box from 45.4 to 46.4 N and 124.2 to 121.9 W (ref:noaa_coops; datums from ref:noaa_coops_mdapi). All report water level every 6 minutes, all have harmonic predictions (37 constituents) and datums on the 1983-2001 epoch, and all have SSCOFS guidance. Eight form the Lower Columbia River PORTS.

| Station | Name | NAVD88 (MLLW above NAVD88, m) | Diurnal range GT (m) | Role here |
|---|---|---|---|---|
| 9440581 | Cape Disappointment | yes (-0.141) | 2.460 | **the sea**: the network's level boundary |
| 9439040 | Astoria (Tongue Point) | yes (+0.066) | 2.624 | check (Kärnä et al. 2015's station) |
| 9440569 | Skamokawa | yes (+0.528) | 2.241 | check |
| 9439099 | Wauna | no | 2.075 | check of the tide's range only (#217) |
| 9440422 | Longview | no | 1.362 | range only (#217); its water temperature is live |
| 9440357 | TEMCO Kalama | yes (+1.660) | 1.117 | check |
| 9439201 | St Helens | yes (+1.845) | 0.979 | check |
| 9440083 | Vancouver | no | 0.967 | range only (#217) |
| 9437540 | Garibaldi (Tillamook Bay, the coast) | no | | not used |

- **No conductivity or salinity** is measured at any CO-OPS station (the conductivity station list is empty; Astoria's and Longview's salinity products return no data). Astoria's water temperature has been off since 8 Oct 2026 ("suspect data").
- **No current meter** is live on the Columbia. The past PORTS meters were Astoria Light 36 (to 10 Sep 2024) and Cathlamet (to 22 Jul 2023). The 2022-2023 survey meters (CLR22xx, CLR23xx) are archived, and the 2013 Mouth of the Columbia River GPS surface-drifter campaign (ref:usgs_mcr2013_drifters) tests particle advection across the bar.
- **The mouth:** Cape Disappointment is the live harmonic station nearest the bar. Jetty A (9440572) and Hammond (9439011) are retired gauges whose harmonic predictions are still published. North Jetty and Point Adams are subordinate to Astoria.
- **Columbia River Datum (CRD).** CRD is the US Army Corps' fixed low-water plane of 1911, defined at each river mile against NAVD88. It is the chart datum above river mile 23; MLLW is below. CO-OPS publishes a `CRD_OFFSET` at the six river stations. The Corps' 2010 table puts CRD above NAVD88 by 0.57 ft at river mile 23, 5.24 ft at Vancouver (106) and 11.78 ft at Bonneville (145) (NOAA Technical Memorandum NOS CS 22, Table D1). The model works on NAVD88 throughout, so it uses no CRD offset.
- **Terms:** public domain (US Government data).

### USGS gauges

All from the USGS Water Data APIs (ref:usgs_waterdata): 15-minute values, provisional, public domain. **No active site in the area reports salinity (00480) or a water-surface elevation on NAVD88 (62620).**

| Site | Name | Live | Role here |
|---|---|---|---|
| 14128870 | Columbia below Bonneville Dam | stage only (NGVD29) | not used: the dam's outflow is the Corps' |
| 14144700 | Columbia at Vancouver | discharge (index velocity, tidal), stage, velocity, tidally filtered discharge (72137), turbidity, sediment | **held out**: the network's flow check |
| 14246900 | Columbia at Port Westward, near Quincy (formerly Beaver Army Terminal) | the same; no conductance, no temperature | **held out** |
| 14211720 | Willamette at Portland (Morrison Bridge) | discharge (tidal), stage, 72137, temperature, specific conductance, nutrients | **held out** |
| 14191000 | Willamette at Salem | discharge, stage | the Willamette reach's release |
| 14197900 | Willamette at Newberg | discharge, stage | the reach's main gauge; with the three below, the falls' inflow |
| 14194150, 14200000, 14202000, 14207500 | South Yamhill at McMinnville, Molalla near Canby, Pudding at Aurora, Tualatin at West Linn | discharge | the reach's tributaries |
| 14207740, 14207770 | Willamette above and below the falls | stage only | below the falls: a check not made yet (NGVD29) |
| 14211010 | Clackamas near Oregon City | discharge | inflow |
| 14142500 | Sandy below Bull Run | discharge, temperature | inflow (about 29 km up) |
| 14220500, 14222500 | Lewis at Ariel (below Merwin Dam), East Fork Lewis near Heisson | discharge | inflow, summed |
| 14243000 | Cowlitz at Castle Rock (below the Toutle) | discharge | inflow (about 27 km up) |
| 14105700 | Columbia at The Dalles | temperature and dissolved gas only | not used |
| 453630122021400 | Columbia near Dodson | temperature | **live (`v1.5.0`, `#301`)**: Bonneville Dam tailwater thermal memory |

- **Tidally filtered flow (72137)** at Vancouver, Port Westward and Portland is hourly. It is published about 36 hours behind the raw discharge (its last value 29 Nov 2026 12:00 PST, the raw at 30 Nov 23:xx).
- **Ungauged:** no live discharge on the Washougal, the Kalama, the Coweeman, the Clatskanie, the Elochoman, Skamokawa Creek, Grays River, the Youngs, the Klaskanine or the Lewis and Clark. None on Multnomah Channel, and none on the Willamette at the falls (14207500 is the Tualatin's).
- The Cowlitz's water-surface-elevation sites (Dike Road, Lexington, Kelso) stopped in Sep 2026. Youngs Bay at Astoria (14252950) gave only depth to bottom, to 16 Jun 2026.

### The US Army Corps of Engineers: Bonneville Dam

- **Outflow, hourly:** CWMS Data API (ref:usace_cwms), series `NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV`.
  - In cfs; values as `[epoch ms, value, quality]`; no login (`Accept: application/json;version=2`).
  - About 1-2 hours behind: its last value was 07:00 UTC when read at 08:06 UTC. 115,200 cfs (3,262 m³/s).
  - Read by `fdmr_adapters.cwms`.
- **The same, by another route:** the Northwestern Division's data query (`nwd-wc.usace.army.mil/dd/common/web_service/webexec/getjson`), in kcfs, with the tailwater and forebay levels (NGVD29: 11.7 ft and 75.5 ft at 06:00 UTC). It also gives a daily series.
- **Forecast:** the Northwest River Forecast Center's Bonneville inflow forecast (BONO3, QI): 6-hourly, about 10 days ahead, in cfs (`nwrfc.noaa.gov/xml/xml.cgi?id=BONO3&pe=QI`). Not read yet. Outflow at a run-of-river dam tracking its inflow is an inference, not confirmed.
- **Terms:** the Corps' pages mark the data provisional. No licence text was found.

### NWS river forecasts and flood stages

From NWPS (ref:nwps):

- **Tidal points:** hourly stage forecasts about 7.3 days ahead (176 values, issued by WFO Portland). Their flow is -9999. Stations: Vancouver VAPW1, Portland PRTO3, St Helens SHNO3, Kalama KLMW1, Longview LOPW1, Port Westward CBAO3, Wauna WAUO3, Skamokawa SKAW1, Astoria ASTO3, and the Willamette below and above the falls (ORCO3, OCUO3).
- **Tributaries:** the Cowlitz at Castle Rock (CASW1) and the Sandy (SNDO3) have 6-hourly stage and flow forecasts for 7 days.
- **Bonneville:** BONO3 has observed stage only.
- **Flood stages (ft; action / minor / moderate / major, and the gauge zero):**

| Gauge | Stages (ft) | Gauge zero |
|---|---|---|
| VAPW1 | 15 / 16 / 20 / 25 | NGVD29 1.82 ft |
| PRTO3 | 17 / 18 / 24 / 28 | NGVD29 1.55 ft |
| SHNO3 | 14.5 / 15.5 / 18 / 21 | NGVD29 0.89 ft |
| LOPW1 | 12 / 13.5 / 15 / 18 | NGVD29 -0.34 ft |
| WAUO3 | 11.5 / 12 / 12.5 / 13 | NGVD29 -1.8 ft |
| ORCO3 | 25 / 27 / 35 / 40 | NGVD29 0 |

- **No flood stage** at Bonneville, Port Westward, Skamokawa or Astoria.
- **NGVD29 to NAVD88:** NOAA's NCAT (ref:ngs_ncat) adds 1.054 m at Vancouver, 1.057 m at Portland, 0.999 m at St Helens, 0.969 m at Longview and 1.017 m at Bonneville.

### Bathymetry and channel geometry

| Source | What | Status here |
|---|---|---|
| **NOAA NCEI CUDEM 1/9″** (ref:ncei_cudem) | Topobathymetry, about 3 m cells, NAVD88. 17 Columbia tiles (`ncei19_*_2024v1`), mouth to Bonneville. Not subject to copyright in the US | **used**: the network's sections, through NCEI's mosaic image service held to the 1/9″ tiles (`fdmr_adapters.ncei_dem`) |
| CUDEM's gap | No tile on the Willamette south of about 45.50 N (the Hawthorne Bridge); the mosaic falls back to ETOPO's 15″ land there | the Willamette's sections from the falls to Portland take the nearest surveyed one (stated in `tidal.json`) |
| USGS CoNED topobathymetric DEM, Oregon and Washington (doi:10.5066/P13HEQBY) | 1 m, NAVD88 (GEOID18), published 5 Oct 2026, CC0; it includes NOAA's surveys from Wallace Island to Sellwood and "Willamette River" | not read: 17 tiles of 1.7-24 GB, and the direct link returned 404. It probably fills the Willamette's gap (#218) |
| USACE eHydro (Portland District) | The navigation channel's condition surveys, weekly. Mouth (CL_00) to 31 Oct 2026; the main channel (CL_01-39) to 25 Nov 2026; Bonneville (CL_40) to 13 Aug 2026; side channels (Cathlamet Bay, Baker Bay, Westport Slough and others); the Willamette (WR_01-03) to 9 Sep 2026 | not used: datum not confirmed (CRD by the chart's notes), feet, State Plane; terms "USACE", licence not confirmed |
| LCEP / USACE 2010 Lower Columbia terrain model | 1 m, from inputs of 2000-2010 | not open: no download link; by request |
| NOAA charts (ENC) | soundings on CRD in the river | not used |

### Research observations: CMOP / SATURN

- **CMOP** is now a program of the Columbia River Inter-Tribal Fish Commission (CRITFC took it on in 2020; ref:cmop_critfc). The old hosts (stccmop.org) do not connect.
- **Live: none confirmed.** The three CMOP data sets on NANOOS's ERDDAP end in late 2025:
  - SATURN-02: meteorology and chlorophyll, to 25 Oct 2025;
  - SATURN-03: nitrate and CDOM only, to 14 Nov 2025;
  - SATURN-07: to 14 Nov 2025.

  The station QA plots stop in 2022.
- **Archived at NCEI** (through NANOOS; dates from the search summaries, the pages timed out):
  - SATURN-01, 2008-2016;
  - SATURN-03, 2008 to Nov 2023;
  - SATURN-07, 2012-2017;
  - SATURN-09, 2014 to Nov 2023;
  - SATURN-10, 2015-2016.
- **CMOP's own forecast** (f33, the "Virtual Columbia River") still runs. Its salinity animation was updated on 30 Nov 2026. It is labelled experimental, for research and education. Its db33 hindcast survives as an atlas.

### The benchmark: Kärnä et al. 2015

The paper is Kärnä et al. 2015, Ocean Modelling 88, 54-71 (ref:karna2015).

- **Periods:** 1-20 May 2012 (the freshet, neap to spring) and 25 Oct-3 Nov 2012 (low flow), each after a 7-day spin-up.
- **What it compares:** SELFE alone, in several configurations. Its best was the fine grid at 36 s with z0 = 1e-4 m. Its domain is the shelf from 39 to 50 N; its river boundary is at Beaver Army Terminal, 86 km up.
- **Stations:** Tongue Point's level; near-bed salinity and temperature at SATURN-01 (19.5 m), NCBN1 (12.0 m) and JETTA (6.4 m); SATURN-03 at 2.4, 8.6 and 13.0 m; and two autonomous vehicles and a winched profiler in the North Channel.
- **Measures:** RMSE, bias, Murphy and Willmott scores. Its best run (Table 2):
  - Tongue Point's level: RMSE 0.23 m, Murphy 0.92, bias -0.18 m;
  - salinity RMSE: 4.57 psu at JETTA, 4.66 at SATURN-03, 12.86 at SATURN-01.

  Skill is worst at high flow and neap tides. It uses no salt intrusion length.
- **Data:** Zenodo (ref:karna2015data), CC BY-NC-SA 4.0. Usable for the model's validation with attribution; not for commercial use.

### What is live, what is archived, what is missing

- **Live:**
  - the sea's level and the river's tide at five NAVD88 stations, and three more on MLLW only;
  - Bonneville's hourly outflow;
  - the gauged tributaries' and the Willamette's flows;
  - tidal discharges at Vancouver, Port Westward and Portland;
  - SSCOFS every 6 hours, 72 hours ahead;
  - NWS stage forecasts 7 days ahead at the tidal points;
  - CUDEM's bathymetry.
- **Archived only:**
  - CREOFS (Oct 2023 to Sep 2024 on the bucket);
  - SATURN's salinity profiles (to 2023 at NCEI);
  - the Kärnä 2012 benchmark;
  - the PORTS current meters (to 2024).
- **Missing:**
  - any live salinity in the estuary (no NOAA, USGS or CMOP station);
  - a live current meter;
  - live flow on the Willamette at the falls, on Multnomah Channel, and on seven tributaries;
  - NAVD88 at Wauna, Longview and Vancouver;
  - open bathymetry for the Willamette above the Hawthorne Bridge (CoNED probably has it).

## 2. The region's design

### Edges

- **Upstream:** Bonneville Dam (river km 235, the tide's limit; Kärnä et al. 2015, Fig. 2). The water there is the dam's measured hourly outflow. On the Willamette the edge is Willamette Falls, the tide's limit there.
- **The sea:** the mouth between the jetties, with its level set by Cape Disappointment's (9440581), 2 km inside the north jetty, on NAVD88. Past its last reading the level is the station's harmonic prediction, moved by the readings' mean difference from it over the day before. The plume past the bar is not in the region. SSCOFS covers it (#215), and the map's extract reaches out to 124.40 W for it.

### Reaches, blocks and handoffs

| Reach | Kind | Block | From, to |
|---|---|---|---|
| `willamette` | river routing | `blocks/willamette.toml` | Salem (14191000) to below Willamette Falls, routed with Newberg (14197900) and the South Yamhill, Molalla, Pudding and Tualatin; 93.9 km on NLDI's river network |
| `tidal` | 1D tidal network, our solver | `blocks/tidal.toml` | The Columbia from Bonneville to the sea (including braided Grays Bay/Oneida vs Astoria and Puget Island Cathlamet vs Clifton channels); the Willamette from its falls to Kelley Point; Multnomah Channel; plus 11 explicit tidal tributaries (Cowlitz, Kalama, Lewis, Lake River, Clatskanie, Elochoman, Grays, Deep, Youngs, Sandy, and Clackamas). **32 junctions, 34 channels** on NHD flowlines and CUDEM bathymetry (`v1.5.0` overhaul, `C92`) |

- **Handoff:** the Willamette reach hands its parcels to the network at the falls (node 9). The network's own inflow there is the sum of Newberg's, the Molalla's, the Pudding's and the Tualatin's flows. That is the gauges' water, as on the Rhine-Meuse, where the network takes its rivers' gauged flows, not the reaches' outflows.
- **Inflows:** Bonneville (the Corps' outflow), the Sandy, the Clackamas, the Lewis (with its East Fork, summed) and the Cowlitz enter at their mouths' junctions. Each is its gauge's flow, taken as it is read: the gauges stand 10-30 km up, and their lags are not yet measured.
- **Why the Willamette's tidal part is in the network:** the tide reaches the falls at low flow, and the river at Portland runs backward on the flood. A river-routing reach cannot carry that.
- **Which block carries the estuary first: our solver's network.** NOAA's model is in the shadow role, as the Bay's SFBOFS is, the other way round from the Bay (where NOAA's mesh publishes). The reasons:
  - the owner's direction (#179) is our solver as the backbone, and a region built on it from the start tests it;
  - SSCOFS's Columbia fields cost 15 GB a cycle to fetch whole, too much for CT 705 every 6 hours until a byte-range or OPeNDAP reader exists;
  - SSCOFS's stations file (49 MB a cycle) already gives its level, currents and salinity at about 40 Columbia stations, which is what a shadow comparison needs first. Its levels at four of them are now read every hourly fetch, a few hundred kilobytes by byte ranges.

  A mesh block for the estuary below Tongue Point (SSCOFS's, or our own 2D) can be carved in later (#178) where the 1D network's single section misses the North and South Channels.
- **Salt: not yet (#216).** No live salinity is measured anywhere in the estuary, so neither the sea's boundary salinity nor a check of the model's exists live. The options, for the owner:
  - SSCOFS's salinity at the mouth as the boundary, and its stations as the check (a model checked against a model);
  - the sea's salinity as a fixed value with its source, checked against the archived SATURN record and the Kärnä 2012 periods as hindcasts;
  - both.

  The salt block (`fdmr_plugins.open_network.salt`) still carries chloride, published as salinity through Knudsen's ratio. Carrying salinity directly is a small, general change (#180) to make when salt is added here.

### Gauges and validation stations

- **Forcing:**
  - Cape Disappointment's level;
  - Bonneville's outflow;
  - the five tributary gauges' flows and the Willamette's four.
- **Checked every cycle** (`network_run` station_checks: the level's RMSE, mean error and the tide's range, model over measured): Astoria (Tongue Point), Skamokawa, Kalama and St Helens, all on NAVD88.
- **NOAA's model beside ours, every cycle** (`station_checks`, `beside`): SSCOFS's nowcast level at its own points beside the same four stations (`asto`, `skam`, `temc`, `sthe`: 147 m, 607 m, 43 m and 69 m from the CO-OPS stations). Each is scored on the same readings over the same hours as ours: the RMS difference with each series' own mean taken off, for SSCOFS (`rmse_tide_m`) and for ours (`ours_rmse_tide_m`); SSCOFS's tidal range over the measured; and its mean offset (`offset_m`), which holds its unstated datum. The validation page shows them (`columbia-station-checks`, from the runner's snapshot).
- **Held out of everything** the network is built or driven from, not yet scored (3.0):
  - the USGS's tidal discharges and tidally filtered flows at Vancouver, Port Westward and the Willamette at Portland;
  - the tide's range at Wauna, Longview and Vancouver (no NAVD88 there);
  - SSCOFS's currents and salinity;
  - the Kärnä 2012 periods as hindcasts.

### Manning's n: a held-out value

The network uses one Manning's n everywhere: 0.026, the Rhine-Meuse's current three-fortnight fitted value (`regions/rhine-meuse/tidal.toml`, #153; replacing the pre-rebuild 0.038 carried at initial launch, #201), carried over unchanged. Because 0.026 was fitted solely to the Rhine-Meuse's tide, here it remains a zero-degree-of-freedom cross-region held-out test rather than a fit to Columbia gauges. Kärnä et al. 2015's best roughness for this estuary (z0 = 1e-4 m) gives about 0.018 by the log law over 10 m of water, and the December 2026 four-station evaluation (`tools/validation/multiregion_mixing_speed_c1/RESULTS.md`) compares 0.018–0.038 directly against 6-minute NOAA CO-OPS levels and NOAA's 3D operational SSCOFS. The longer-term aim remains a closure tied to bed grain/form roughness rather than a regional constant (section 4).

### Flood stages

The Weather Service's stages at Vancouver, Portland, St Helens, Longview, Wauna and Oregon City (section 1) are built into `flood_stages.toml` by `fdmr_runner.flood_build stages`. That step needs a published cycle's geometry and levels. Each stage is put on NAVD88 by NCAT and used only where its observed stage agrees with the network's level within 0.3 m (`flood.DATUM_CHECK_M`).

Built on 1 Dec 2026 from a cycle run by hand in the development box (the cycle of 22:45 UTC), to be built again from the runner's first:

- **Used:** Wauna and Oregon City below the falls (the gauge less the model, on average 0.05 m and -0.26 m).
- **Not used:**
  - Portland, St Helens and Vancouver (-0.43, -0.51 and -0.62 m): the network's level runs high upriver, as its station checks show;
  - Longview (+0.37 m, the other way; NOAA's station there has no NAVD88 to check the gauge's datum by);
  - Oregon City above the falls, by its rating: it gives 2.7 times the model's flow (995 against 366 m3/s over the cycle's 15 days), where the USGS gauges agree with the model (Newberg 364 m3/s; the Willamette at Portland's tidally filtered flow 396 m3/s).

### The map

A Protomaps extract over (-124.40, 44.80, -121.85, 46.45), including the modeled Willamette near Salem (`region.toml` [basemap]). The earlier 2 Dec 2026 extract was 128 MB and stopped at 45.30° N, north of the model's 44.944893° N endpoint. The revised extract must pass a full published-geometry coverage check and the [main-only basemap activation workflow](../basemap.md); changing the display box does not extend the physical model.

### Its cost on CT 705

Measured on 1 Dec 2026 (UTC) on this PC, in the WSL `fdmr-dev` box, one process a step, with `/usr/bin/time`. CT 705's efficiency cores are slower, so allow about twice the computing time. The fetch waits mostly on the agencies (a 1 s pause between requests to one host), so it changes little.

| Step | Time | Peak memory |
|---|---|---|
| fetch, the first: 16 days of every series and the Willamette gauges' channel measurements, 46 requests | 105 s | 66 MB |
| fetch, hourly: the newest readings, 31 requests (NOAA's and the Corps' held when under 2 hours old) | 43 s | 49 MB |
| network: our solver, 17.3 days at 300 s (4,995 steps; 1.4 s of it solving), 16 days published | 1.9 s | 45 MB |
| publish: both reaches, the ledger; 3.5 MB | 3.6 s | 89 MB |

With SSCOFS's stations (1 Dec 2026, 23:30-23:50 UTC, the same box, `fdmr_runner.stepstat`):

| Step | Time | Peak memory |
|---|---|---|
| fetch, the first: as above, with 8 days of SSCOFS's nowcast station files (31 files of 4.2 MB, each fetched whole, 7,564 levels) on their own queue beside USGS's | 218 s | 72 MB |
| fetch, hourly: the newest readings, and SSCOFS's newest station file when one has landed (one every 6 hours, about 10 s from this box) | 40 s | 65 MB |
| network, with the checks beside SSCOFS | 3 s | 53 MB |
| publish | 6 s | 90 MB |

- **Hourly:** a little under a minute, most of it waiting on the agencies. Its memory peak is under 0.1 GB. Its own times are below.
- **The network build** (`fdmr_runner.network_build`, run once by hand; its result is committed) took 10 min 55 s and 44 MB, nearly all of it waiting on NCEI's service.
- **SSCOFS's fields** are not in these numbers: they are not read (#215).

### Its timetable

Since 1 Dec 2026 each region runs its own cycles at its own times (`fdmr_runner.schedule`; `runner/README.md`, "What runs"). A region's `[schedule]` in `region.toml` sets them, in UTC. No two regions may start within 5 minutes of each other, and all still share the cycle lock. The Columbia's `[schedule]` in `region.toml` is live since 2 Dec 2026, on the owner's go-ahead (a `[schedule]` is what makes `runner/schedule/install.sh` give a region its timers):

| Cycle | When (UTC) | What it does here | Time |
|---|---|---|---|
| hourly | :35, except 09 | fetch, our solver, publish | about 1 min (section above; about 1.5 min on CT 705) |
| nightly | 09:35 (01:35 Pacific Standard Time) | the same, with channel measurements, recalibration and the nightly regime (hindcast, scores) | about 2-3 min, estimated: the first fetch's 105 s, the network and publish, and a hindcast of the same size |
| delta (when SSCOFS's fields are read, #215) | 01, 07, 13 and 19:35, hourly skipping them | the same as hourly, with SSCOFS's fields | not measured |

- **The hourly cycle at :35** is 15 minutes from the Bay-Delta's :20 and the Rhine-Meuse's :50, and 21 from the test region's :56.
  - At 00, 06, 12 and 18 the Bay-Delta's 6-hourly cycle holds the lock from :20 to about :42. The Columbia's hourly cycle then waits up to about 7 minutes and is done before the Rhine-Meuse's :50.
  - So it skips none of those hours.
- **The nightly cycle at 09:35** comes after the region's own midnight (08:00 UTC) and after the Bay-Delta's nightly at 08:05. The hourly cycle skips 09, which the nightly covers.
- **SSCOFS's station levels need no cycle of their own.** The hourly fetch takes each nowcast station file once it lands (4.2 MB). Only its fields would want the delta cycle (#215):
  - SSCOFS runs at 03, 09, 15 and 21 UTC. Its files land on NOAA's bucket, which `fdmr_adapters.noaa_ofs` reads, about 3 h 25 min later: at 06:25, 12:25, 18:25 and 00:25.
  - Those are the Bay-Delta's 6-hourly lock windows. So the first free start after each is an hour later, at :35.
  - NOMADS has the files about 1 h 35 min sooner, if that ever matters.
  - The cycle is built from the region's reaches since #180: a reach with `kind = "2d-field"` and `flow_source = "noaa-ofs:sscofs"` gets NOAA's field driver (`fdmr_runner.drivers`) in the `full` cycle (named `delta` before). Whether that driver's module reads SSCOFS is stage 2's to check.
- **Checked** with `python -m fdmr_runner.schedule check` on 1 Dec 2026, against the live timetable on a copy of the regions:
  - the stage-1 proposal (hourly and nightly);
  - stage 2's (with the `full` cycle, then named `delta`).
  - Neither clashes.
- **Memory** is not the limit. Every step stays under 0.1 GB, and CT 705 has 12 GB since 1 Dec 2026, still on 8 efficiency cores.

**The network's first run against its stations**, the week to 1 Dec 2026 08:15 UTC (`station_checks`), with Manning's n held at the Rhine-Meuse's 0.038 (its value until 1 Dec 2026; 0.026 there since, #201):

| Station | Level RMSE | Mean error | Tidal range, model over measured |
|---|---|---|---|
| Astoria (Tongue Point) | 0.209 m | -0.08 m | 0.88 |
| Skamokawa | 0.388 m | +0.05 m | 0.65 |
| Kalama | 0.358 m | +0.23 m | 0.48 |
| St Helens | 0.433 m | +0.34 m | 0.38 |

- **At Astoria** the level is as good as Kärnä et al.'s best SELFE run there (RMSE 0.23 m, ref:karna2015).
- **Upriver the tide is damped too much:** to 0.38 of its range at St Helens. That is what a roughness higher than this estuary's would do, and Kärnä's z0 points the same way (about 0.018 against 0.038).
- **One week is not a validation.** But it is the first held-out result of the Rhine-Meuse's fitted n on another estuary: on this evidence a constant n does not carry across. That is the owner's question 2 (section 4).

**Beside NOAA's SSCOFS**, the week to 1 Dec 2026 23:30 UTC, on the readings SSCOFS's nowcasts cover (1,596 of each station's 1,681). The tide's RMS error is taken with each series' own mean off, since SSCOFS's file states no datum; its offset is its mean less the readings' mean on NAVD88:

| Station | Ours: RMSE, mean error, range ratio (all readings) | The tide's RMS error: ours | SSCOFS | SSCOFS's range ratio | SSCOFS's offset |
|---|---|---|---|---|---|
| Astoria (Tongue Point) | 0.213 m, -0.085 m, 0.87 | 0.198 m | 0.117 m | 0.97 | -1.02 m |
| Skamokawa | 0.392 m, +0.052 m, 0.65 | 0.394 m | 0.133 m | 1.02 | -1.04 m |
| TEMCO Kalama | 0.364 m, +0.236 m, 0.47 | 0.279 m | 0.123 m | 1.19 | -0.99 m |
| St Helens | 0.438 m, +0.343 m, 0.38 | 0.276 m | 0.142 m | 1.20 | -1.06 m |

- **SSCOFS's tide is closer** at every station: its RMS error is 0.12-0.14 m, ours 0.20-0.39 m.
- **Its range is right at Astoria and Skamokawa and 20% large at Kalama and St Helens;** ours falls to 0.38 of the measured at St Helens.
- **Its offset is steady,** -0.99 to -1.06 m at all four: its level's zero lies about a metre above NAVD88 here. Nothing is fitted to it.

### The network as built (and the `v1.5.0` 34-channel overhaul, `C92`)

Initial build (`30 Nov 2026`): 10 channels, 306.9 km, 220 sections. In Release **`v1.5.0`** (`9 Dec 2026`, `C92`), live map and hydraulic diagnostics exposed an out-of-order mainstem wiring (`cowlitz -> lewis -> st-helens -> kelley-point`, forcing `~4,000 m³/s` northward from `lewis` to `st-helens` and creating a head mound that reversed Multnomah Channel southward) plus `2,000 m` over-bank marsh bleed at Scappoose Bay and unrepresented lower-estuary braids and tributaries.

`fdmr_runner.network_build` (`v1.5.0`, `regions/columbia/tidal.json`): **32 junctions, 34 channels**, sections every 1.5 km at most from NOAA NCEI CUDEM 1/9":

- **True upstream mainstem topology:** `cowlitz -> kalama -> st-helens -> lewis -> lake-mouth -> kelley-point -> sandy -> bonneville`, restoring physical northward Multnomah Channel discharge (`+193.8 m³/s` Willamette -> St Helens, confined to `150–475 m` bank-to-bank width along all 195 NHD vertices at `-1.0` to `-13.6 m` CUDEM bed depth).
- **Braided lower estuary & island splits:** splits the lower estuary around **Grays Bay / Oneida vs Astoria / Tongue Point** (`desdemona-split -> skamokawa`) and around **Puget Island** (`Cathlamet Channel` north vs `Clifton` shipping fairway south), plus **11 explicit tributary channels** (`Cowlitz`, `Kalama`, `Lewis`, `Lake River`, `Clatskanie`, `Elochoman`, `Grays`, `Deep`, `Youngs`, `Sandy`, and `Clackamas`) and live Dodson (`USGS 453630122021400`) tailwater temperature (`#301`).
- **14-day `C92` verification (`2026-11-23 .. 12-07 UTC`, zero Columbia-fitted parameters `n = 0.026`):** beats **live 3D NOAA `SSCOFS` at all `4/4` Columbia tide stations simultaneously** — **Astoria `0.133 m` (`0.134` common vs `SSCOFS` `0.139 m`)**, **Skamokawa `0.150 m` (vs `SSCOFS` `0.152 m`)**, **Kalama `0.120 m` (`0.121` vs `SSCOFS` `0.135 m`)**, and **St Helens `0.116 m` (`0.117` vs `SSCOFS` `0.150 m`, `-22.0%`)** — while cutting held-out **Port Westward (`14246900`) USGS tidal discharge RMSE by `-87.4%` (`18,106 -> 2,274 m³/s`, `r = 0.929`**, Portland `14211720` `200.2 m³/s`, `r = 0.906`; Vancouver `14144700` `425.9 m³/s`, `r = 0.879`).

- **The Columbia:** 229.7 km from the jetties to Bonneville; the literature gives 235 km (Kärnä et al. 2015).
- **Widths, bank to bank:**
  - the estuary channel (105 km, to Longview): 0.7-12.4 km, a median of 4.9 km;
  - above Longview: 0.3-3.9 km;
  - the Willamette: 0.25-1.3 km;
  - Multnomah Channel: 0.2-2 km.
- **The deepest bed:** 37 m below NAVD88, at the bar's scour.
- **Unsurveyed sections:** 15, all on the Willamette south of 45.50 N (CUDEM's gap).
- **Two limits of the topobathymetric banks rule show:**
  - the first section, at the jetties, reaches along the open coast;
  - an island wider than `bank_m` cuts a section to one channel (at 35.6 km, 1.25 km wide).

  Both are listed in `tidal.toml`; a water mask is the remedy (section 3).

### What the engine needed (#180)

Each was met in general, for any region, not for this one:

1. **A network names its line and bed sources** (`network_build`: `lines`, `bed`, `banks`). Rijkswaterstaat's waterway network and survey were wired in. Now each is one of the registered sources:
   - lines: `pdok`, `nhd`, `osm`;
   - beds: `rws_bathymetry`, `ncei_dem`.

   The Rhine-Meuse's `tidal.toml` now names its own.
2. **Banks on a topobathymetric model** (`banks = "land"`, `bank_m`). A survey of the water only gives its banks by its extent. A model of land and water needs a rule: the bank is where the ground stays above the section's `top` for `bank_m`. A channel may set its own `top` and `bank_m`. A channel off the model's coverage may take a neighbour's section at their shared junction (`sections_from`).
3. **NCEI's CUDEM adapter** (`fdmr_adapters.ncei_dem`). It is national: any US coast or estuary.
4. **NOAA's tide stations as region stations, on a datum asked for.** `fetch` read CO-OPS only for the map's stations, on MLLW. MLLW changes along a river, so a network needs a geodetic datum.
   - A `[[stations]]` entry of source `noaa-tides` is now fetched (levels, temperature, tide predictions), on its `datum`.
   - Each level is stored with its datum, and a series is never mixed.
5. **The sea's level past its last reading from a tide prediction.** `forecast_from` may name a `quantity`: the station's own harmonic prediction, moved by the readings' mean difference from it over the day before. `network_run` takes the run's end from the same series.
6. **A junction may take several gauges' summed flow.** A river with no gauge where it enters can take its gauges above and on its tributaries.
7. **The Corps' CWMS series** (`fdmr_adapters.cwms`, a national adapter): a dam's outflow where USGS gauges only its stage.
8. **A station is placed in a wide channel's water.** A station was refused if more than 1,500 m from every channel's line. NHD's line through the estuary runs along the Washington shore, 5.8 km from Tongue Point.
   - Each section now keeps its banks' offsets (`banks_m`).
   - A station inside them is in the channel's water.
9. **A check that every series a network reads is one its region fetches** (`tests/test_network_regions.py`, for every region with a network).

Still Delta- or Rhine-shaped, found here and left for #180:

- **The cycle's clock needs a river-routing reach.** `publish.cycle_times` takes the region's first one as the cycle's clock, so a region of tidal network alone could not publish. The Columbia has the Willamette, so it is not blocked.
- **The salt block carries chloride only** (`open_network.salt`), published as salinity by Knudsen's ratio. A region measuring salinity or conductance needs salinity carried directly.
- **`network_run`'s station checks compare levels on one datum.** A station without NAVD88 (Wauna, Longview, Vancouver) needs a check of the tide's range alone.
- **River forecasts are read from CNRFC and Rijkswaterstaat only** (`publish.py` branches on each, #180 item 6). NWRFC's need a third branch, or better, a general forecast adapter interface.

### One cycle by hand on the runner

Before the region went live (2 Dec 2026) it had no `[schedule]`, so no timer ran it. This is how its first cycle was run by hand, apart from the live regions, and still the way to try a change to it without publishing:

- under the cycle's lock, so it never overlaps the live cycles;
- into a scratch folder with a store of its own, so nothing is published beside the live regions and the shared store gains nothing;
- each step recorded by `fdmr_runner.stepstat`, with its time and peak memory.

As the `fdmr` user on CT 705, on the deployed tree (main):

```sh
cd ~/fdmr/python
T=/srv/fdmr-data/scratch/columbia; R=../regions/columbia; PY=~/venv/bin/python
mkdir -p $T/network/published $T/publish && printf '[' > $T/steps.json
flock -w 1500 /srv/fdmr-data/.cycle.lock sh -c "
  $PY -m fdmr_runner.stepstat $T/steps.json fetch -- $PY -m fdmr_runner.fetch $R $T/fdmr.sqlite --days 16 --pause 1 &&
  $PY -m fdmr_runner.stepstat $T/steps.json network -- timeout 600 $PY -m fdmr_runner.network_run $R $T/fdmr.sqlite $T/network/published &&
  $PY -m fdmr_runner.stepstat $T/steps.json publish -- $PY -m fdmr_runner.publish $R $T/fdmr.sqlite $T/publish --with-reach $T/network/published/latest"
printf ']' >> $T/steps.json && cat $T/steps.json
```

The first fetch asks for 16 days of everything (8 of SSCOFS's stations). Later ones fetch only the newest readings, as the hourly cycle does. The cycle's `--no-measurements` is left off the first time so the Willamette gauges' channel measurements come in. The checks, ours and SSCOFS's, are in the network's `reach.json`:

```sh
$PY -c "import json; [print(c) for c in json.load(open('$T/network/published/latest/reach.json'))['station_checks']]"
```

Once the region runs live, its validation snapshot is taken as the others' are (`tools/validation/snapshot.py`, its usage line), into `tools/validation/snapshots/columbia.json`, and the flood stages are built again from its first published cycle (`python -m fdmr_runner.flood_build stages ../regions/columbia /srv/fdmr-data/publish/columbia/<cycle> --bbox -124.40 45.30 -121.85 46.45`).

## 3. What is done, and what is left

Done for #194 (1 Dec 2026) and expanded in Releases 1.5.0 and 1.6.0 (9-10 Dec 2026):

- the region, its network and its Willamette reach, expanded from 10 channels to 34 channels in 1.5.0 (braided Grays Bay/Oneida and Puget Island/Cathlamet splits, NHD Multnomah Channel confined to its CUDEM thalweg, 11 explicit tributaries, and live Dodson tailwater temperature `#301`) and to **55 channels, 4 single-counted storage pools, and 2 controlled culverts** in 1.6.0 (Skipanon entering the Columbia directly at Warrenton per USACE, Baker Bay + Chinook River, Youngs Bay + Lewis & Clark River, Coal Creek Slough & Coweeman River at Longview/Kelso, 3-connection Vancouver Lake with Burnt Bridge Creek + reversing Lake River/Salmon Creek + twin 1.83 m one-way tide-gated Flushing Channel culverts per `ref:usgs_sir2014_5201`, Sauvie Island Sturgeon Lake with Gilbert River + date-gated Dairy Creek reopened Nov 2018, Washougal River, and Johnson Creek `14211550`);
- validated against 2013 USGS Mouth of the Columbia River GPS surface drifters (`ref:usgs_mcr2013_drifters`, `C94C`: 86.2% 3-hour along-channel skill gain vs persistence, 11.7 min bar-crossing MAE), the 2010-2012 USGS Vancouver Lake water budget (`C96A`), the Feb 1996 vs May-Jun 1997 opposite-regime flood confluence reversal (`C96B`), and the sealed Nov 2021 Atmospheric River holdout (`C97`);
- NOAA's SSCOFS beside our network at four stations, every cycle (`station_checks`, `beside`), plus held-out USGS tidal discharges at Port Westward (`14246900`), Portland (`14211720`), and Vancouver (`14144700`);
- its validation page's checks (`tools/validation/checks.toml`, `columbia-station-checks` and `columbia-first-checks`);
- its flood stages, built from a hand-run cycle;
- its timetable, live in `region.toml`;
- its edge route, in `runner/web/edge-route.caddy`, live on the edge (CT 703).

Left, each in milestone 3.0:

- SSCOFS's fields beside the network: its map, currents and salinity (#215);
- salt, and the layered wedge scored by tidal phase (#216);
- the held-out flows, the tide's range without NAVD88, and the Kärnä 2012 periods (#217);
- a water mask, the tributaries' lags, and CoNED for the Willamette above Portland (#218);
- NWRFC's forecasts through one forecast interface (#219);
- which Manning's n to test here (#201).

## 4. Open questions for the owner

1. **Salt with no live salinity:** SSCOFS's salinity as the sea's boundary and check, a fixed sea salinity checked against the archived SATURN record, or both?
2. **Manning's n:** keep the Rhine-Meuse's 0.038 as the held-out test, take the value Kärnä's roughness gives (0.018), or start the bed-type closure now?
3. **SSCOFS's role:** its levels at the stations are read now (cheap). Its Columbia fields too (#215)?
4. **The Kärnä data's licence:** CC BY-NC-SA 4.0. Is non-commercial use acceptable for the validation page?
5. **The plume:** is the bar the region's edge for now, with the plume left to SSCOFS?
