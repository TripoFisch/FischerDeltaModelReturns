# 800-km Amazon zero-salt macrotide, Yolo Bypass & Varzea canopy sponge (isolated BioSideCar), and anoxic methylmercury (C8)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/amazon-varzea-yolo-mehg-c8-20261208.html) · Whole-system quality assessment · 2026-12-08 · completed

Verified 800-km Amazon zero-salt freshwater macrotidal wave propagation against 180,000 m3/s outflow in SaintVenant (3.69 m Macapa -> 0.204 m Santarem -> 0.083 m Obidos in 1.0 s), validated a strictly decoupled BioSideCar floodplain canopy sponge against real California Yolo Bypass (USGS 11453000) atmospheric-river floods (-54.2% stage RMSE in Jan 2023 train; -49.4% blind stage RMSE in Feb 2024 held-out: 0.5691 -> 0.2877 m), and demonstrated residence-time-gated anoxic methylmercury enrichment (10.57x at DO < 1.5 mg/L vs 1.0x in fast channels).

## Question

Does Sturgeon accurately propagate an 800-km zero-salt freshwater macrotidal wave, does an isolated BioSideCar floodplain canopy sponge improve blind overbank flood stage on Yolo Bypass (USGS 11453000), and how does canopy detention residence time gate anoxic methylmercury export (#278)?

## Method

Solved a 40-reach (800 km) Amazon SaintVenant model forced by Q = 180,000 m3/s at Obidos and a 3.70 m M2 tide at Macapa (10 days, dt = 300 s) plus a 160-km 2-layer Layered mouth salinity intrusion check.

Fetched hourly USGS 11453000 (Yolo Bypass near Woodland) discharge and stage across Jan 2023 (816 h, 290 overbank h) and blind held-out Feb 2024 (816 h, 611 overbank h), routing over surveyed 24,012 m yolo.json length across three arms: (1) confined channel, (2) bare 3,800 m floodplain (n = 0.028), and (3) floodplain receiving pure delta_manning_n (+0.0367) and delta_area_fraction (0.1177) from external BioSideCar.

Coupled a 35-day floodplain DO + Hg(II)/MeHg redox box model across channel-only (1.1 d), bare floodplain (4.8 d), and vegetated canopy-sponge (18.5 d) detention regimes.

## Measured

Simulated vs published Kosuth et al. (2009) / Gallo & Vinzon (2005) Amazon tidal range from Macapa (km 0) to Obidos (km 800).

Overbank flood stage RMSE and bias at USGS 11453000 across 290 train and 611 blind held-out flood hours, plus anoxic hours and MeHg enrichment.

## Results

Amazon 800-km tidal range decayed physically from 3.69 m (Macapa) to 2.62 m (Gurupa, flow reversing to -8,135 m3/s), 0.204 m (Santarem km 640, observed 0.20-0.45 m), and 0.083 m (Obidos km 760, observed 0.05-0.22 m) in 1.0 s wall time.

On blind held-out Feb 2024 Yolo Bypass floods (peak 1,007.4 m3/s), external BioSideCar floodplain canopy drag cut overbank stage RMSE by 49.4% vs bare floodplain (0.5691 -> 0.2877 m, bias -0.444 -> -0.181 m) and increased detention residence from 21.6 to 33.1 h.

Extended 18.5-day vegetated floodplain detention drove 390 anoxic hours (min DO 0.964 mg/L) and a 10.57x MeHg concentration peak (0.846 vs 0.080 ng/L), whereas 1.1-day channel and 4.8-day bare floodplain floods remained oxic (>= 6.60 mg/L, 1.0x MeHg).

## Physics

Supported across all three coupled mechanisms: 800-km quadratic tidal damping matches published Amazon profile, compound floodplain canopy roughness cuts blind Yolo flood stage RMSE by 49.4%, and hypoxia threshold gates MeHg.

## Prediction

Blind Feb 2024 Yolo Bypass (USGS 11453000, 611 overbank flood hours) stage RMSE cut by 49.4% vs bare floodplain (0.5691 -> 0.2877 m) and 93.2% vs confined channel (4.254 -> 0.2877 m) with zero biology inside core routing.

## Decision

Promote compound floodplain storage + strictly isolated BioSideCar canopy roughness/SOD coupling and DO-gated first-order transformative pollutant methylation (#278).

## Limitations

Yolo Bypass compound routing used kinematic-diffusive 12-reach finite volumes with fixed 3,800 m active floodplain width rather than full 2D shallow2d bathymetry; Lisbon/Liberty Island downstream tidal backwater should be coupled in full-Delta integration.

Suite C8-C MeHg methylation rates use literature redox kinetics pending field-paired Yolo Bypass / Cosumnes MeHg event calibration.

## Reproduction

python3 tools/validation/amazon_varzea_yolo_mehg_c8_20261208/run_c8.py

## Record history

- 2026-12-08 · Pre-registered amazon-varzea-yolo-mehg-c8-20261208 prior to execution.
- 2026-12-08 · Completed 800-km Amazon macrotide, Jan 2023 / Feb 2024 Yolo Bypass USGS flood validation, and MeHg hypoxia runs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/amazon-varzea-yolo-mehg-c8-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/amazon-varzea-yolo-mehg-c8-20261208.json)
