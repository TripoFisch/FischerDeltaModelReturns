# Frozen Release v1.5.0 14-Day All-Shipping-Regions Reality & Incumbent Bakeoff plus 34-Channel Columbia and 47-Channel Netherlands Network Overhaul (C92)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Executed the frozen Release v1.5.0 14-day all-shipping-regions benchmark (2026-11-23T00:00:00Z to 2026-12-08T00:00:00Z, C92, SHA-256-locked across layered.rs, waves.rs, biology.rs, ice.rs, thermal.rs, sediment.rs, lib.rs, shoal.py, network_build.py, and columbia/rhine-meuse tidal.toml) across all three live watersheds (sf-bay-delta, columbia, rhine-meuse) head-to-head against incumbent v1.4.0 (C82, 74ef00c2), baseline v1.3.0 (C34, 99634e0f), operational agency 3D/1D models (NOAA 3D SFBOFS, NOAA 3D SSCOFS, DWR DSM2-style 1D, Rijkswaterstaat/SOBEK-style 1D, NOAA Harmonics, and raw offshore buoys), and 11 multi-year climate/lunar holdouts (93 campaigns total: E1 + C1-C92). (1) SF Bay-Delta: form-drag-free signed per-layer Golden Gate (C84) + 2nd-order Sweby Minmod TVD TransientBranchedSalinity1D driven by absorbed SaintVenant tidal flows (C88) cut 14-day 5-station salinity RMSE by 21.3% vs v1.4.0 and 31.4% vs 1D (2,856.5 -> 2,249.2 uS/cm vs 1D 3,280.1 and v1.3.0 8,871.1; Benicia upper 5,983.5, lower 7,280.1 uS/cm; Rio Vista flow r = 0.883; Port Chicago stage 0.208 m), cut 5-climate 4-inland RMSE to 1,295.5 uS/cm (-18.4%), beat 1D on the Feb 2024 flood by -34.2% (1,401.6 vs 2,131.5 uS/cm), rescued Jun 2023 snowmelt to 2,281.6 uS/cm (-37.4%) via m_wind = 0.35 (C90), and cut Feb 2024 Mallard storm turbidity RMSE by -54.1% (30.79 -> 14.12 NTU) via live Freeport USGS 11447650 forcing (C85B). (2) Columbia River 34-channel overhaul + CUDEM dam-tailwater thermal routing (#301, C85A, C92): unfolding the St Helens-Lewis mainstem reversal, confining 195-point NHD Multnomah Channel to its -1.0..-13.6 m CUDEM thalweg past Scappoose (+193.8 m3/s true northward flow, 150-475 m width), splitting Grays Bay/Oneida and Puget Island (Cathlamet vs Clifton), and adding 11 explicit tributaries with zero Columbia-fitted parameters (n = 0.026) beat live 3D NOAA SSCOFS at ALL FOUR (4/4) Columbia tide gauges simultaneously (Astoria 0.133 vs 0.139 m, Skamokawa 0.150 vs 0.152 m, Kalama 0.120 vs 0.135 m, St Helens 0.116 vs 0.150 m) and cut Port Westward held-out USGS discharge RMSE by 87.4% (18,106.3 -> 2,274.0 m3/s, r = 0.9289; Portland r = 0.9061; Vancouver r = 0.8786), while surveyed CUDEM hydraulic depth (11.4 m) + cloud cover solved the Aug 2023 heatwave warm bias (1.118 -> 0.236 C, -78.9%; Nov 2026 0.254 C; untouched 20 C crossings 0.251 & 0.212 C). (3) Rhine-Meuse top-interface wind entrainment (C86, C89) + 47-channel Netherlands canal/lake expansion (C92): set_top_wind_entrainment(0.55) ran in 91.9 s (~15x faster than v1.3.0) and cut 14-day 5-station median chloride RMSE by 21.3% vs v1.4.0 and 26.0% vs 1D SOBEK (523.5 -> 412.0 mg/L vs 1D 556.5 and v1.3.0 626.5; windy days 265.5 mg/L; Willmott 0.657; 5-climate mean 870.6 vs 1,001.3 mg/L), while expanding the live Dutch 1D network from 29 to 47 channels (IJsselmeer, Markermeer, Randmeren, Amsterdam-Rijnkanaal, Lekkanaal, Noordzeekanaal/IJmuiden, and Gouwe/Oude Rijn/Katwijk) preserved core 10-station tide RMSE identically at 0.047 m (0.0000 m delta) and scored 183.4 mg/L chloride RMSE at Oranjesluizen.

## Question

When frozen into Release v1.5.0 alongside the full 34-channel Columbia estuary/tributary overhaul and 47-channel Netherlands canal/lake expansion, how does the complete Wave-1 and Wave-2 physics stack perform over the 14-day reality bakeoff across all three live watersheds against incumbent v1.4.0, baseline v1.3.0, and government 3D/1D models?

## Method

Built and verified the 34-channel Columbia network (NOAA NCEI CUDEM 1/9" + USGS NHD) and 47-channel Netherlands network (PDOK NWB + OSM + Rijkswaterstaat 1 m bathymetry + 4 TOP10NL harbour/Biesbosch pools), rebuilt display_water.json from zoom-12 Protomaps PMTiles water polygons, and verified >5.0 km basemap coverage clearance on both regions.

Executed matched 14-day before-vs-after Preissmann SaintVenant + transport simulations over 2026-11-23T00:00:00Z..2026-12-07T00:00:00Z alongside the frozen C83-C91 multi-climate California, Columbia, Rotterdam, and Bosphorus physics suite, recording SHA-256 fingerprints across 11 core Rust, Python, and regional TOML files.

## Measured

14-day live multi-agency observations across sf-bay-delta (dual-depth USGS 11455780 Benicia, 15-min CDEC MAL/ANH/JER/EMM, USGS 11455420/11337190/11447650, NOAA 9414863/9414750/9414523/9415144, NDBC 46026/46237), columbia (NOAA 9439040/9440569/9440357/9439201/9440422 beside live 3D SSCOFS, held-out USGS 14211720/14144700/14246900 tidal discharges, USACE Bonneville, USGS 453630122021400 Dodson, NDBC 46029/46050/46211/46243), and rhine-meuse (Rijkswaterstaat water levels and multi-depth chloride including Keteldiep, Schellingwouderbrug/Oranjesluizen, Surinamekade, and IJmuiden + KNMI wind).

## Results

Columbia 34-Channel Overhaul (C92): Unfolding cowlitz -> kalama -> st-helens -> lewis -> lake-mouth -> kelley-point, confining 195-point NHD Multnomah Channel to 150-475 m width (-1.0..-13.6 m CUDEM bed, +193.77 m3/s northward Willamette->St Helens flow), routing clatskanie-mouth onto the -19.15 m Columbia shipping channel, and splitting Grays Bay/Oneida and Puget Island (Cathlamet vs Clifton) beat live 3D NOAA SSCOFS at all 4/4 gauges (Astoria 0.133 vs 0.139 m; Skamokawa 0.150 vs 0.152 m; Kalama 0.120 vs 0.135 m; St Helens 0.116 vs 0.150 m) and improved all 3/3 held-out USGS discharge gauges (Port Westward RMSE 18,106.3 -> 2,274.0 m3/s, r = -0.200 -> +0.9289; Portland 215.3 -> 200.2 m3/s, r = 0.9061; Vancouver 456.4 -> 425.9 m3/s, r = 0.8786).

Netherlands 47-Channel Overhaul & Rotterdam Wind Entrainment (C86, C89, C92): Adding 18 central & northern canals and lakes (Ketelmeer node 30 -> IJsselmeer -> Markermeer -> Oranjesluizen, Randmeren, Amsterdam-Rijnkanaal, Lekkanaal, Het IJ -> Noordzeekanaal -> IJmuiden, and Gouwe -> Oude Rijn -> Katwijk) held core 10-station centered tide RMSE unchanged at 0.047 m (0.0000 m delta) with 183.4 mg/L chloride RMSE at Oranjesluizen, while 3-layer set_top_wind_entrainment(0.55) dropped 14-day 5-station Rotterdam chloride RMSE to 412.0 mg/L (-21.3% vs v1.4.0 523.5, -26.0% vs 1D SOBEK 556.5, windy 265.5 mg/L, Willmott 0.657, 91.9 s).

SF Bay-Delta Minmod TVD Salinity, CUDEM Dam Thermal & Storm Turbidity (C84, C85, C88, C90): Signed Golden Gate with form drag OFF + Minmod TVD coupled SaintVenant Delta advection dropped 14-day 5-station salinity RMSE to 2,249.2 uS/cm (-21.3% vs v1.4.0, -31.4% vs 1D; Benicia 5,983.5 upper / 7,280.1 lower; Feb 2024 flood 1,401.6 vs 1D 2,131.5 uS/cm; 5-climate 4-inland 1,295.5 uS/cm), Dodson->Longview CUDEM thermal routing dropped Aug 2023 heatwave RMSE from 1.118 to 0.236 C (Nov 2026 0.254 C), and live Freeport turbidity cut Feb 2024 Mallard storm RMSE from 30.79 to 14.12 NTU (-54.1%).

## Physics

Above-sill baroclinic face apertures (layer_aperture_above) paired with signed per-layer ocean fluxes (eliminating empirical Carquinez form drag), conservative 2nd-order Sweby Minmod TVD flux-limited branched 1D tidal advection driven by absorbed SaintVenant channel momentum, top-interface-only Kato-Phillips/Wu wind-shear pycnocline entrainment (set_top_wind_entrainment), surveyed CUDEM hydraulic-depth dam-tailwater kPa thermal routing, live river storm washload forcing, true geographic river-braid Preissmann network topology, and 0-violation BioSideCar isolation.

## Prediction

Release v1.5.0 improves substantially over incumbent v1.4.0, baseline v1.3.0, and 1D/harmonic/3D comparators across all three live regions: 2,249.2 uS/cm 14-day 5-station Bay-Delta salinity (-21.3% vs v1.4.0, -31.4% vs 1D; 1,401.6 uS/cm Feb 2024 flood), 412.0 mg/L 14-day Rotterdam 5-station median chloride (-21.3% vs v1.4.0, -26.0% vs 1D SOBEK; windy 265.5 mg/L), 0.236 C Aug 2023 and 0.254 C Nov 2026 Columbia Dodson->Longview thermal RMSE, 14.12 NTU Feb 2024 storm turbidity (-54.1%), 4/4 Columbia tide-station wins over live 3D NOAA SSCOFS (0.133, 0.150, 0.120, 0.116 m) plus -87.4% Port Westward discharge RMSE (r = 0.9289), and 0.047 m (0.0000 m delta) core Dutch tide RMSE across the expanded 47-channel Netherlands network.

## Decision

Tag and publish GitHub Release v1.5.0 permanently tied to the SHA-256-locked C92 bakeoff receipt (preserving v1.3.0 at 99634e0f and v1.4.0 at 74ef00c2 untouched), deploy the 34-channel Columbia and 47-channel Rhine-Meuse networks and validated display_water.json masks live to CT 705 and CT 703, and publish the Release v1.5.0 14-day reality vs incumbent & agency scorecard on tripofisch.com/sturgeon/.

## Limitations

Live 3D NOAA SFBOFS still beats reduced 1D-branch water levels inside upper Suisun Bay at Port Chicago (0.0723 vs 0.208 m) and NOAA Harmonics leads at the southern tip of Redwood City (0.1063 vs 0.2131 m), so DSM2 and SFBOFS/WCOFS remain the default Bay-Delta map carriers.

Ungauged Yolo Bypass flood washload entering Rio Vista downstream of Freeport accounts for the remaining peak-limb Feb 2024 turbidity deficit, and extreme multi-month Rotterdam droughts (Oct 2022) require upstream longitudinal salt dispersion across the 1D Lek/Oude Maas river seams.

## Reproduction

Check out git tag v1.5.0, verify SHA-256 file hashes against frozen_v150_sha256 in tools/validation/v150_grand_multiclimate_and_network_overhaul_20261209/evidence/c92_v150_grand_14day_bakeoff.json, and run cargo test --release && pytest && python -I tools/lab_notebook.py --check.

## Record history

- 2026-12-09 · Completed C92 frozen Release v1.5.0 14-day all-shipping-regions bakeoff and 34-channel Columbia / 47-channel Netherlands open-data network overhaul.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.json)
