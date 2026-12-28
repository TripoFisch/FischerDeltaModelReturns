# SF Bay-Delta Suisun shoal capacitors, 2-layer Ri-braking, and sensor depth/bank operator (C4)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sfdelta-shoal-trapping-c4-20261208.html) · Delta salinity · 2026-12-08 · completed

Tested 2-layer Richardson-braked baroclinic exchange, surveyed Grizzly/Honker/Sherman shoal tidal-trapping capacitors, confluence density braking, and a depth/bank-alcove sensor operator across 180 measured days of Suisun-to-Rio Vista EC (2018) and two 21-day 15-minute live USGS windows (2024). Zero-fit tidal-prism conductance cuts Ryer Island (#45) 180-day MAE by 41.5% (771.0 -> 451.2 uS/cm), 2-layer Ri-braking cuts blind Sep-Nov lower Sacramento (#44/#156) MAE by 56%-89% across CSE/SSI/RVB, and 2L+shoals cuts blind Jersey Point 15-min RMSE by 68.1% (2,655.7 -> 847.5 uS/cm), while under-intruding Port Chicago on idealized 1 km rectangular beds.

## Question

Can 2-layer Ri-braked baroclinic exchange and Grizzly/Honker/Sherman shoal tidal-trapping capacitors resolve Ryer Island open-water shoal blending (#45) and lower Sacramento salinity over-spreading (#44/#156) without local seaward harms?

## Method

Evaluated zero-fit tidal-prism conductance G = A_bay * h_sill / L_conn for Grizzly (38 km2) and Honker (19 km2) Bays at Ryer Island over 180 days (Jun-Nov 2018) of suisun-gates-2018/measured.csv, and calibrated 1D constant dispersion vs. 2-layer Ri-braked dispersion strictly on Jun-Aug 2018 before scoring blind on Sep-Nov 2018 at CSE, SSI, and RVB.

Ran a 6-arm 15-minute live USGS NWIS + NOAA CO-OPS corridor ablation (fdmr_py.Layered PortSplitMinmod + Grizzly/Honker/Sherman shoal capacitors + confluence brake + depth/bank operator) calibrated on Sep-Oct 2024 and tested blind on Nov-Dec 2024.

## Measured

180 daily EC records across GZL, HON, RYC, MAL, CSE, SSI, RVB (suisun-gates-2018/measured.csv) and 3,458 matched 15-min USGS 00095 EC pairs at Benicia (11455780), Port Chicago/Mallard (11455508), and Jersey Point (11337190).

## Results

Zero-fit tidal-prism conductance predicts a 75.04% Grizzly Bay weight at Ryer Island (measured median 70.83%, DSM2 1D 51.50%), reducing 180-day RYC MAE by 41.47% (771.0 -> 451.2 uS/cm) and bias from -752.2 to +183.0 uS/cm.

On 90 blind autumn days (Sep-Nov 2018), Ri-braked baroclinic dispersion cuts MAE at Collinsville from 2,666.8 to 304.5 uS/cm (-88.6%), Sherman Island from 1,217.4 to 530.7 uS/cm (-56.4%), and Rio Vista from 124.0 to 51.4 uS/cm (-58.5%).

In the 15-min corridor, 2L + shoal capacitors conserve salt to 3.8e-16 relative error and cut blind Window B Jersey Point RMSE by 68.1% (2,655.7 -> 847.5 uS/cm), but under-predict Port Chicago/Mallard mean EC (696 vs 9,425 uS/cm) on simplified 1 km beds.

## Physics

Tidal-prism conductance (w_GZL = 0.750 vs 0.708 measured) and Ri-braked baroclinic dispersion decay supported on Suisun/Sacramento data; rectangular 1 km corridor under-predicts deep Carquinez-Port Chicago wedge intrusion.

## Prediction

Blind gains at Ryer (-41.5% MAE), Collinsville (-88.6%), Sherman (-56.4%), Rio Vista (-58.5%), and Jersey Point (-68.1% RMSE); local harm at Port Chicago/Mallard in simplified corridor geometry.

## Decision

Promote tidal-prism shoal-junction conductance (#45) and Ri-braked baroclinic dispersion decay (#44/#156) onto surveyed full-Delta bathymetry before production activation so Port Chicago Carquinez sill depth is preserved.

## Limitations

Simplified 1 km rectangular corridor omits Carquinez Strait's 25-32 m scour trench, throttling seaward bottom-wedge inflow past Benicia.

24-h M2 persistence remains lower in short-lead RMSE than unassimilated free-running physics, motivating Campaign C10 warm-window assimilation.

## Reproduction

python3 tools/validation/sfdelta_shoal_trapping_c4_20261208/run_c4.py

## Record history

- 2026-12-08 · Pre-registered sfdelta-shoal-trapping-c4-20261208 prior to inspecting held-out scores.
- 2026-12-08 · Completed 2018 Suisun/Lower-Sac and 2024 live 15-min USGS ablations; disclosed Port Chicago simplified-bed harm.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sfdelta-shoal-trapping-c4-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sfdelta-shoal-trapping-c4-20261208.json)
