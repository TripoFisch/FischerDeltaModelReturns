# Campaign C8: 800-km Amazon Zero-Salt Macrotide, Yolo Bypass Canopy Sponge (Isolated `BioSideCar`), & Anoxic MeHg (#278)

- **Commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **Suite C8-A (800-km Amazon Freshwater Macrotide in `SaintVenant` + `Layered`, `1.0 s` wall time):**
  - Propagates Macapa `3.69 m` spring M2 range inland against `180,000 m3/s` outflow: flow reverses through Gurupa (`km 160`, range `2.62 m`, `-8,135..+302,930 m3/s`), attenuating to **`0.204 m` at Santarem (`km 640`, obs `0.20-0.45 m`)** and **`0.083 m` at Obidos (`km 760`, obs `0.05-0.22 m`)**, while holding salinity inland of `km 25` to `<= 0.25 psu` (`0.000 psu` across the freshwater tidal river).
- **Suite C8-B (Real California Yolo Bypass `USGS 11453000`, `yolo.json` `24.012 km`, Strict `BioSideCar` Isolation):**
  - `BioSideCar` externally emitted pure `delta_manning_n = +0.0367` & `delta_area_fraction = 0.1177` (zero biology in core routing).
  - **Jan 2023 AR Flood (Train, `290` overbank flood hours, peak `1,492 m3/s`):** Overbank stage RMSE drops from `6.589 m` (no floodplain) -> `0.8333 m` (bare floodplain `n = 0.028`) -> **`0.3819 m` (`-54.2%`, `BioSideCar` canopy sponge)**.
  - **Feb 2024 AR Flood (Blind Held-Out, `611` overbank flood hours, peak `1,007 m3/s`):** Overbank stage RMSE drops from `4.254 m` (no floodplain) -> `0.5691 m` (bare floodplain) -> **`0.2877 m` (`-49.4%` vs bare floodplain, bias `-0.444 -> -0.181 m`)**, increasing mean flood detention residence time from `21.6 h -> 33.1 h`.
- **Suite C8-C (Residence-Time Gated Floodplain Hypoxia & Anoxic Methylmercury Export):**
  - Channel-only (`1.1 d`, `min DO 7.60 mg/L`) and bare floodplain (`4.8 d`, `min DO 6.60 mg/L`) experience `0` anoxic hours (`1.0x` background `0.08 ng/L` MeHg), whereas vegetated canopy-sponge detention (`18.5 d` + litter SOD) drives `390` anoxic hours (`min DO 0.964 mg/L`), producing a **`10.57x` `MeHg` enrichment peak (`0.846 ng/L`)**.
