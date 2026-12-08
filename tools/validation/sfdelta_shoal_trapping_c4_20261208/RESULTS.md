# Campaign C4: SF Bay-Delta Suisun Shoal Capacitors, 2-Layer Ri-Braking, & Sensor Operator

- **Commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **Suite C4-B (`suisun-gates-2018/measured.csv`, 180 measured days):**
  - **Issue #45 (Ryer Island `RYC` between Grizzly `GZL` & Honker `HON`):** Zero-fit tidal-prism conductance (`0.7504` vs empirical `0.7083` and DSM2 1D `0.5150`) cuts 180-day `RYC` MAE by **`41.47%` (`771.0 -> 451.2 uS/cm`, bias `-752.2 -> +183.0 uS/cm`)**.
  - **Issues #44/#156 (Blind Held-Out `Sep-Nov 2018` Lower Sacramento Decay from `MAL`):** 2-layer Ri-braked baroclinic dispersion improves **3/3 stations**: `CSE` MAE **`-88.6%` (`2666.8 -> 304.5 uS/cm`)**, `SSI` MAE **`-56.4%` (`1217.4 -> 530.7 uS/cm`)**, `RVB` MAE **`-58.5%` (`124.0 -> 51.4 uS/cm`)**.
- **Suite C4-A (Live 15-min `1,729`-pair USGS Corridor):** 2L + Grizzly/Honker/Sherman shoal capacitors cut blind Window B `Jersey Point (11337190)` RMSE by **`68.1%` (`2655.7 -> 847.5 uS/cm`, daily MAE `2408.8 -> 400.7 uS/cm`)** with `3.8e-16` shoal mass conservation, while under-intruding `Port Chicago/Mallard` on simplified rectangular `1 km` bathymetry without Carquinez scour depth (disclosed local harm).
