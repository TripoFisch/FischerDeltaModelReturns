# Release v2.0.0 9-Region Expansion (Humboldt Bay, Mississippi-Atchafalaya Delta, Bosporus), Protomaps Basemaps, 48-h Saint-Venant Smoke & Zero-Fallback Live Verification (C150)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/v200-grand-9region-14day-bakeoff-and-basemaps-c150-20261218.html) · Whole-system quality assessment · 2026-12-18 · completed

Expanded Sturgeon from 6 to 9 live single-counted watersheds under zero-fallback signed scorer_guard and enforced environment.toml World Contracts (9/9 valid, 0 schedule clashes across 10 staggered regions) in Campaign C150 (Entry #67; 67 total Lab Notebook studies across E1 + C1-C150). Extracted and coverage-verified Protomaps vector basemaps for Humboldt Bay (4.67 MB, 161 shoreline features, 135/135 = 100.00% wet vertices), Lower Mississippi-Atchafalaya Delta (35.76 MB, 6,141 shoreline features, 2,292/2,296 = 99.83% wet vertices, NOAA 8761927 899.7 m from pontchartrain-fw), and Istanbul's Bosporus & Golden Horn (15.03 MB, 99 shoreline features, 62/62 = 100.00% wet vertices). All three new regions passed 48-h open_network.drive + Rust SaintVenant smoke tests with finite water levels and salinities. Humboldt Bay achieved LIVE_NOAA_USGS_VERIFIED (3,576 pairs, 0.2548 m pred RMSE, r = +0.994), Mississippi-Atchafalaya scored PARTIAL under honest live gauge gaps alongside exact 0.0% May 2011 record-flood closure, and the standalone 2-layer Bosporus prototype flagged CHECK_SILL_HEAD (open item for v2.0.1).

## Question

Do the three new v2.0.0 regions (Humboldt Bay, Lower Mississippi-Atchafalaya Delta, and Bosporus) pass World Contract checks, >=5.0 km Protomaps basemap coverage, real-shoreline wet medial alignment, clash-free scheduling across 10 regions, and finite 48-h Saint-Venant + salinity simulation, and what do live NOAA/USGS checks and the 2-layer Bosporus prototype honestly show?

## Method

Extracted humboldt-bay.pmtiles, mississippi-atchafalaya.pmtiles, and bosporus.pmtiles on 32-vCPU RunPod jj9y7o0fwyegpq, generated unioned z=12+14 Protomaps display_water.json files, and aligned all channels down wet medial fairways.

Ran 48-h open_network.drive + Rust SaintVenant + salinity smoke checks verifying finite node_z, end_q, and pool_c across all three new regions.

Fetched live 14-day NOAA CO-OPS and USGS NWIS series under zero-fallback sign-preserving fdmr_runner.scorer_guard, verified the May 2011 Mississippi flood ledger, and ran the standalone 2-layer Bosporus exchange prototype.

## Measured

Live Dec 2026 NOAA CO-OPS 6-min water levels at 9418767 (North Spit, Humboldt Bay), 8761724 (Grand Isle), and 8761927 (New Canal Station, Lake Pontchartrain); USGS NWIS 15-min discharge at 11481000 (Mad River), 11477000 (Eel River), 07374000 (Baton Rouge), and 07381590 (Wax Lake Outlet); Protomaps z=0..15 MVT vector tiles; and published USACE May 2011 Mississippi flood peaks.

## Results

All 9 live regions pass environment.toml World Contracts with 0 schedule clashes across 10 staggered regions; 0 rectangular pools in all 5 newer regions (33 legacy bbox-style pools in rhine-meuse, columbia, and ny-harbor lack inline coords).

Humboldt Bay, Mississippi-Atchafalaya, and Bosporus all passed 48-h Saint-Venant smoke checks (finite levels and salinities) and >=5.0 km Protomaps basemap coverage checks; Humboldt Bay achieved LIVE_NOAA_USGS_VERIFIED (r = +0.994), Mississippi-Atchafalaya achieved PARTIAL (4 gauges returned null/0 obs in this live fetch window) + 0.0% May 2011 mass error, and Bosporus 2-layer prototype honestly reported CHECK_SILL_HEAD.

## Physics

Each new watershed joins single-counted 1D tidal fairways to real Protomaps shoreline basin pools (0 rectangular boxes) with zero double-counting. Deepening Humboldt Bay's intertidal/subtidal pools to -1.8/-1.9 m prevented explicit low-water drying overflows in transport/__init__.py, and routing pontchartrain-fw along wet southern Lake Pontchartrain water brought interior holdout NOAA 8761927 within 899.7 m. Prescribed outer boundary gauges (9418767, 8760922, 8761305, 8764227) are flagged held_out = false while interior stations remain held out.

## Prediction

9/9 live World Contracts valid, 0 schedule clashes across 10 regions, and all 3 new regions finite on 48-h Saint-Venant water levels and salinities (humboldt-bay -0.974..+0.976 m, mississippi-atchafalaya -0.280..+2.315 m, bosporus -0.040..+0.340 m). Humboldt Bay: 3,576 pairs at NOAA 9418767 (0.2548 m RMSE, r = +0.994), Mad 15.91 / Eel 50.59 m3/s, 69.1%/30.9% North/South Bay tidal prism (114.2 Mm3). Mississippi-Atchafalaya: Baton Rouge 9,278.0 m3/s, Wax Lake 2,050.9 m3/s, 3,576 obs at 8761724 & 8761927, and 0.0% mass-balance error on the May 2011 42,475 m3/s record flood (20,784.5 < 35,396 m3/s Carrollton cap). Bosporus 2-layer prototype: +24,900.9 m3/s upper / -47,355.1 m3/s lower (both south, two_way_exchange = false, CHECK_SILL_HEAD).

## Decision

Promote all three new watersheds to live production in Release v2.0.0 with dedicated .pmtiles basemaps and Caddy routes, while keeping live gauge gaps in Mississippi-Atchafalaya honestly null/partial and tracking Bosporus 2-layer sill-head + Lodos wind-vector coupling as an open v2.0.1 physics item.

## Limitations

During the live C150 fetch window, USGS 07374525 (Belle Chasse), 07381490 (Simmesport), 07381600 (Morgan City), and NOAA 8760922 (SW Pass) returned no observations and are honestly reported as null/0 under scorer_guard. In the standalone 2-layer Bosporus prototype, a 0.30 m barotropic head drove both layers southward (-47,355.1 m3/s north-positive lower flux) and the 14 m/s SW Lodos wind vector needs projection onto the 180-deg strait bearing. Bosporus boundary stage relies on Open-Meteo Marine steric sea level via IspraAdapter rather than a direct Turkish tide gauge.

## Reproduction

Check out git tag v2.0.0 and execute python tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/run_c150_v200_grand_9region_14day_bakeoff_and_severe_events.py with network access and fdmr_py installed, verifying sha256 = d4d9ad6dabe88a796d044edcae978bed4cdf38bc885005b1e8f44c5b0226f71f.

## Record history

- 2026-12-18 · Expanded live Sturgeon platform from 6 to 9 complete watersheds with Protomaps .pmtiles basemaps, real shoreline pools, 48-h Saint-Venant verification, and honest zero-fallback live scoring for Release v2.0.0.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/v200-grand-9region-14day-bakeoff-and-basemaps-c150-20261218.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/v200-grand-9region-14day-bakeoff-and-basemaps-c150-20261218.json)
