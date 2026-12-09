# Post-Bakeoff Root-Cause Diagnosis & Wave 5 Remediation (`C41–C46`, Following `v1.3.0` / `C34`)

- **Baseline release evaluated:** `v1.3.0` (`99634e0f02f2f0bf7826b99aac84d6981d0d2297`, `C34` 14-day multi-region benchmark `2026-11-24` to `2026-12-08 UTC`)
- **Compute environment:** Active 32-vCPU Linux pod (`runpod-bay`)

## Summary of Findings & Verified Fixes

1. **River-Mouth Bar Waves (`C45`, `#298`):**
   - *Failure in `C34`:* SF Bar (`NDBC 46026 -> 46237`) wave-height RMSE spiked to `1.5217 m` (vs. `0.4281 m` no-current shoaling) and Columbia Bar (`NDBC 46029 -> 46243`) to `0.6798 m` (vs. `0.5487 m`).
   - *Root causes:* (a) `np.gradient` on raw irregular/duplicate NOAA tide timestamps produced `NaN`, and Python `max(0.48, NaN)` silently returned `0.48`, locking `1.443x` peak ebb steepening onto every wave for 14 days; (b) raw Golden Gate throat speed (`1.35 m/s` across `1.65 km`) was applied unattenuated `10.2 km` offshore at `NDBC 46237`.
   - *Verified remediation (`evidence/c45_summary.json`):* Uniform monotonic resampling dropped SF Bar RMSE to `0.4505 m`, and zero-fit Albertson frictional plane-jet spreading (`1.35 -> 0.243 m/s` at `10.2 km` SF Bar; `1.55 -> 0.809 m/s` at Columbia Bar) cut **SF Bar RMSE by `-71.7%` (`1.5217 -> 0.4301 m`)** and **Columbia Bar RMSE by `-16.8%` (`0.6798 -> 0.5657 m`)**.

2. **San Francisco Bay Water Levels vs. Live 3D NOAA `SFBOFS` & Carquinez Salinity (`C41` & `C46`, `#299`, `#300`):**
   - *Failure in `C34`:* Unbranched 1-corridor Bay water levels scored `0.1107 m` at Richmond and `0.3861 m` at Port Chicago (vs. live 3D `SFBOFS` `0.0581 m` and `0.0723 m`), while applying Borda-Carnot form drag across wide-bay width jumps over-damped Carquinez flushing (`+8,098` to `+9,100 uS/cm` salty bias).
   - *Verified remediation (`evidence/c41_summary.json`, `evidence/c46_summary.json`):*
     - Branching the `450 km2` South SF Bay basin at its physical **Central Bay (`node 0`, Presidio `9414290`)** junction (avoiding the `+75 min` choke lag seen when branching inland of Richmond in `C41`) with wetting/drying North Bay mudflats dropped **Richmond RMSE to `0.0394 m` (`0.0 min` lag — beating live 3D `SFBOFS` `0.0581 m` by `-32.2%` and NOAA Harmonics `0.0747 m` by `-47.3%`)** and cut **Port Chicago RMSE by `-51.7%` (`0.3861 -> 0.1864 m`)**, while exposing Redwood City's `1.358x` quarter-wave funnel amplification (`1.073x` in a uniform 2-reach branch).
     - Gating form drag strictly to narrow bedrock throats (`W < 1,600 m`) + hypsometric wetting/drying mudflats slashed 14-day **Benicia Strait salinity RMSE to `5,570.19 uS/cm` (`-49.3%` vs. 1D `10,976.07 uS/cm` and `-43.4%` vs. all-face drag `9,848.03 uS/cm`, cutting daily MAE to `3,430.5 uS/cm`)**.

3. **Columbia River 14-Day Water Levels vs. Live 3D NOAA `SSCOFS` (`C46`):**
   - *Gap in `C34`:* `raw_pts` pre-allocated `440` columns instead of `len(sv.points()) == 470`.
   - *Verified result (`evidence/c46_summary.json`, `n = 3,361` points):* Zero-Columbia-fitted Sturgeon (`manning = 0.026` transferred unchanged from Rhine-Meuse) scored **`0.1040 m` centered RMSE at Astoria (`9439040`) — beating live 3D NOAA `SSCOFS` (`0.1448 m`) by `-28.2%`**, NOAA Operational Harmonics (`0.1976 m`) by `-47.4%`, and legacy `n = 0.038` (`0.1901 m`) by `-45.3%`, while cutting upriver St Helens (`9439201`) error by `-34.3%` (`0.3164 -> 0.2078 m`).

4. **Tide-Gated Intertidal Mudflat Exposure Heat Budget (`C42`, `#296`, `#297`):**
   - *Verified remediation (`evidence/c42_summary.json`):* Gating 5-band intertidal mudflat air-water heat exchange by actual tide submergence cut September 2024 heatwave warm bias at Mallard/Suisun more than in half (`+0.275 -> +0.130 degC`, RMSE `0.410 degC` vs. `1.132 degC` unheated) and cut Jersey Point temperature RMSE by `-38.6%` (`2.264 -> 1.391 degC`, beating channel-only `1.520 degC`).

5. **Digital Twin Tributary Closure & Daily-EC Identifiability (`C44`, `#223`):**
   - *Verified finding (`evidence/c44_summary.json`):* Adding `USGS 11446500` American River inflow raised blind 2024 Yolo Fremont Weir spill correlation from `0.0 -> 0.542` (`409.2 -> 393.9 m3/s` RMSE) while proving Sacramento Weir and Feather/Sutter split inflows above Verona are also required; confirmed daily-averaged historical `FAL` observations lack 15-minute velocity-reversal phase needed to separate the 2021 False River rock barrier from agricultural return drains without raw sub-daily tidal flow telemetry.
