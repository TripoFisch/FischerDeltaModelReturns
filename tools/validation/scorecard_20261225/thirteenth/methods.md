# Reproducing the thirteenth review

The baseline is aa455a91cb760b9262f801683be001faedb8e622. The promotion checks were recorded at f04cbdb and the Dutch choice at feef8f5. No selection was changed after validation. `verify13.py` checks the archived pairs, dates, same-sized samples, tide windows, conservation, previous results, withheld periods and decisions. The reported storm and salinity experiments are historical and do not modify a production forecast. The California and Rotterdam salt trials use the prior model's conventions, including 554 mg/L of chloride per PSU equivalent.

## Numerical execution

Build `fdmr-py` from this revision with the default layered feature. Use the project's Python environment with NumPy, SciPy and tifffile, Node.js and the local experiment dependencies from the [previous methods](../twelfth/methods.md). The Rust build here used `cargo build -p fdmr-py --release --locked`. Make the resulting Python extension importable as `fdmr_py`. Extract the source snapshots listed in [inputs.json](inputs.json) together. Set `FDMR_EVIDENCE_ROOT` to the absolute checks-data directory. Set `FDMR_RESULTS` to a fresh absolute output directory for numerical reproduction. Leave it unset for the standard-library archive checks and unit tests.

Run these commands from the thirteenth folder. Use `FDMR_JOBS` to limit parallelism. The full rerun executes every method in [experiments.json](experiments.json), irrespective of its outcome.

```
python verify13.py
python run_thirteenth.py test
python run_thirteenth.py preferred rotterdam pia
python run_thirteenth.py preferred benicia flood
python run_thirteenth.py
```

The preferred command handles only the relevant historical periods. Tests read the checked-in results. Numerical runs will write to the default evidence directory if no separate output path is provided. Each source snapshot preserves the earlier clock, QC and coverage conventions. No interpolated chart values enter a score.

## Water levels and salt

We retained the Hartel loop and bottom exchange from the [previous review](../twelfth/README.md). The operations are based on [Rijkswaterstaat SR101, pages 26–27](https://waterberichtgeving.rws.nl/data/579-25-sr101_stormvloedrapport_pia_met_bijlagen.pdf#page=26). Ramps between documented operations and the model's minimum one percent opening are approximations. We tested leakage, layer-specific gate travel, altered river background, friction, constant dispersion and gradual recovery after closure. A shorter dispersion length throughout the year increased pooled deep error. We retained 440 m except in the river-dominated initial state described in [selection.md](selection.md).

The frozen rule uses the first 288 ten-minute forcing samples. It selected 55 m only for January 2024 and Storm Pia in the primary test. The Pia mean deep concentration at the mouth was 9,407 mg/L, just below the 9,418 mg/L threshold. Treat that sensitivity and the failed extra high-flow test as limits on transfer to other events. The two validations check the combined method under ordinary initial conditions. Neither validates the actual gate travel schedule again. Comparisons include all 17 development plus two validation periods, with no extra weight for the post-opening subset. All pooled errors use the number of paired observations. Timing uses the first maximum inside each pre-existing tide interval.

The model's pressure difference is approximated by the difference in stage between the Hoek van Holland seaward Maeslant station and Maassluis. The model samples are cells 4 and 13, representative of the reach. The 73 ten-minute samples span 18:00 UTC on 21 December to 06:00 UTC on 22 December 2023. The [Hartel barrier is 40 m west of the bridge](https://aandeslagmetdeomgevingswet.nl/publish/pages/157053/1220082-001-hye-0015-v4-r-waquaproductieberekeningenrijn-maasmonding.pdf#page=29). Cell 85 on its inland side has 5 cm error against the bridge. The opposite side gives 71 cm and is retained for comparison. Scheurhaven returned no usable data. No verified flow series was available for the fork. Stage does not independently verify the salt flux. The diagnostic sections in `section-*-pia.json` record level and three chloride values for cells 4, 5, 13, 18, 22, 25, 29, 33, 37, 55, 58, 59 and, on the loop, 75, 84 and 85.

We tested the frozen choice again outside the protocol after finding both reserved periods started in the ordinary regime. Kept the original and the barrier-only comparison at 440 m for every period. Deep RMSE in mg/L follows.

| Start of spin-up | Previous | Canal and gates | Frozen |
| --- | --- | --- | --- |
| 15 Jan 2023 | 52.3 | 52.9 | 52.9 |
| 20 Nov 2022 | 638.5 | 585.4 | 585.4 |
| 14 Feb 2024 | 213.9 | 213.7 | 249.5 |
| 15 Jan 2025 | 300.2 | 297.9 | 297.9 |

The 20 November 2023 input was missing 276 deep ocean values, exceeding the 144 limit. The same dates one year earlier replaced that window. Only February activated the shorter length. In that case peak MAE worsened from 324 to 422 mg/L, with 348 at 440 m. These supplemental cases have no bearing on selection and remain outside the promoted set.

## Current reversal

The opt-in bottom stress is symmetric between the two deepest layers. The increase in the interfacial drag coefficient is the face coefficient times `-4uv / ((u-v)² + 1e-12)` for opposite adjacent velocities u and v. It vanishes at slack, applies equally to both directions and leaves the entrainment law alone. The same stress enters both rows of the implicit momentum solve with opposite signs and separate areas. Empty coefficients leave the default path unchanged. The longitudinal dispersion setter changes only the existing transport parameter between time intervals.

The main comparison `brak10` uses 0.001 on faces 18 through 28, including the bridge section. Other trials varied strength, location, persistence, shear stability and layer movement. At face 23 the minimum after 15:00 UTC changed from about +0.01 to −0.03 m/s. Positive points inland. [NOAA Martinez](https://tidesandcurrents.noaa.gov/ports/ports.html?id=s06010) returned no currents for 10–14 February 2024 in our queries for the default bin, bins 1 and 16 and all bins. The [bridge station](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) provides the two conductivity records, 19 and 71 feet above bed. The independent grading series is conductivity. The previous benchmark's westward velocity proxy partitions the same 171 and 309 samples. The final five days form an overlapping guard within the 19-period pool.

## Keansburg

We cropped 1,728 by 1,440 original pixels from the [2018 NOAA CUDEM tile](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/northeast_sandy/ncei19_n40x50_w074x25_2018v2.tif) with Rasterio using `relief.py`. The 1/9 arc-second elevations are in NAVD88. The sample is in the cell centred over the nearest pixel at least one metre below zero connected to the bay by four neighbours. The [gauge description](https://pubs.usgs.gov/wdr/WDR-NJ-03-1/pdf/WDR03.Vol1.pdf#page=199) places it downstream of a tide gate. We kept the terrain intact. Subcell storage uses sorted elevations and shared face ridges. The model does not resolve individual gate operations or establish the 2012 state of the structure.

The previous directional-wave parent replays matched exactly. Their second inverse pass supplied six-minute elevations along a northern transect about 1.6 km offshore. We interpolated them across the new northern edge. Other local edges are closed. The local solve includes wind, Coriolis, drag and advection with wetting and drying. Parent wave effects enter through that edge. No additional breaking-wave setup is calculated inside the nest. The one-way coupling conserves volume separately within each grid. Nested time steps range from 2 to 4 seconds. The highest relative volume residual was below 2 × 10⁻¹⁵. All nine probes stayed wet under the subcell storage criterion.

Both parent grids used local cell sizes of 94 by 82 m and 63 by 55 m. Sandy on the 233 m parent also used 47 by 41 m. The finer three crests on that parent were 3.871, 3.867 and 3.864 m, respectively. Compare with the [published storm tide](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24). The [figure 18A](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) trace is visual context only. The December 2022 and January 2024 results use the 63 m nest on the 372 m parent. None passed all checks.
