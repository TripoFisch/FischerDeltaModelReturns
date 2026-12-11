# Sturgeon `v1.9` Development Campaign — 46-Experiment Review Summary (`C119`–`C129`)

**Date:** `2026-12-11 UTC`  
**Base Shipping Tag Evaluated (Untouched):** `v1.8.0` (`316a28cb4492f08a3e63cb8a69d7dfbd08cab24e`)  
**Campaign Directory:** [v190_dev_46experiment_elucidation_20261210](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210)  
**Verification Manifest:** [v190_master_46experiment_verification_manifest.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/v190_master_46experiment_verification_manifest.json) (`42/42` External Reviewer items `Reviewer_#1`..`Reviewer_#42` + `4/4` Additive physics/biology/Red-scorecard items `Additive_#43`..`Additive_#46b` verified under strict RFC-8259 JSON)  
**RunPod Compute Hygiene:** Executed across 32-vCPU ephemeral worker `fdmr-compute-32vcpu-v19` (`j503uh2kqmedxd`), then immediately terminated ([runpod_j503uh2kqmedxd_termination_receipt.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/runpod_j503uh2kqmedxd_termination_receipt.json); **`0` active FDMR pods remaining, \$0.00/hr active FDMR spend**).

> [!IMPORTANT]
> **Development Hold — Zero Defaults Selected or Deployed:** Per standing instructions for the `v1.9` development cycle, **no candidate parameters have been promoted into shipping configs, no `v1.9.0` tag has been cut, and live `v1.8.0` deployments on CT 705, CT 703, and `tripofisch.com` remain 100% untouched**. Every result below—including negative and falsifying outcomes—is preserved side-by-side for external review and follow-on batch design.

---

## Executive Overview & Campaign Architecture

```mermaid
flowchart LR
    Base["Frozen Shipping v1.8.0 (316a28cb)"] --> Src["Checksummed Primary Sources (Nature MOESM3-7, OEHHA 2010, WSP 1899-G, PP 582-A, Caplow 2003/2004, EDI 876.9)"]
    Src --> G1["Group I: Primary-Source Rescores & Tracer Replays (C119, C120, C121 — 14 items)"]
    Src --> G2["Group II: Cross-Spill & Multi-Substrate Oil (C122 — 5 items)"]
    Src --> G3["Group III: Benthic & Food-Web Bioaccumulation (C123 — 5 items)"]
    Src --> G4["Group IV: Regional Estuaries, Straits, Lakes & Dams (C124, C125, C126 — 13 items)"]
    Src --> G5["Group V: Six Watershed Contaminant Mechanisms (C127 — 6 items)"]
    Src --> G6["Group VI: 4-Region Green's Atlases, Uncertainty & Pareto (C128, C129 — 4 items)"]
    G1 --> Rev["v1.9 Review Gate (No Selection / No Deploy -> Next Experiment Batch)"]
    G2 --> Rev
    G3 --> Rev
    G4 --> Rev
    G5 --> Rev
    G6 --> Rev
```

### Nine Headline Findings That Change How We Judge `v1.8` → `v1.9`

1. **Missouri 1967 Parcel Quadrature vs. Bank Storage (`Reviewer_#2, #3, #19`, [c120](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c120_missouri_1966_1967_parcel_transverse_and_duwamish_1965.json)):** Omaha's published sampling intervals vary from `16.5` to `124.0 min`. At **zero bank storage (`β = 0`)**, switching only from concentration weights `C_i` to flux quadrature `Q · C_i · Δt_i` cuts Plattsmouth 19-sample RMSE by **`51.2%` (`0.2039 → 0.0995 ppb`)** and lifts `>46 h` late-tail mass from **`5.52% → 8.88%`** (`[33, 68 h]` windowing had **`0.000%`** effect because `0` parcels arrived after `68 h`). Carrying forward physical bend-drift + dike-pocket storage (`β = 0.048`) constrained on Blair's 10 transverse sections (`Reviewer_#19`) lowers Plattsmouth RMSE further to **`0.0719 ppb`** (`10–90%` spread `7.552 h` vs observed `7.764 h`).
2. **Lake 658 Verbatim *Nature* Rescore & 16 Recaptured Pike (`Reviewer_#4, #16`, [c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.json)):** `C113`'s embedded lake-trout curve (`17.21 ng/g`) is permanently retired. Scored directly against verbatim *Nature* 601:74–78 (`MOESM3..7`) ANCOVA length-standardized series (`475 mm` Northern Pike, `535 mm` Lake Whitefish) with `2001–2007` parameters frozen, age-cohort `M3` cuts 8-year (`2008–2015`) Northern Pike recovery RMSE from **`234.59 ng/g` (`M1`) and `229.27 ng/g` (`M2`) to `26.84 ng/g` (`-88.3%`)** (vs `66.06 ng/g` ifadult ages are averaged without `475 mm` length standardization), while simultaneously predicting `B(t)/B(2007) > 1.0` across all **16 recaptured adult pike (`29` post-2007 recapture events; observed median `1.104`, mean `1.381`)**. By contrast, **Lake Whitefish (`535 mm`) remains an open biological calibration target**: `M3` (`45.54 ng/g`, bias `+41.78 ng/g`) and `M2` (`46.09 ng/g`) both overpredict whitefish during recovery relative to `M1` (`26.45 ng/g`, bias `+22.40 ng/g`).
3. **Yolo Bypass Whole-Mercury Drainage Closure & 2017/2024 Transfer (`Reviewer_#5, #39`, [c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.json)):** Exporting mobile inorganic precursor `IHg` with floodplain drainage (`11,998.49 g` exported of `16,494.19 g` inlet `IHg`; `3,115.83 g` retained in `IHg_sed`; `53.63 g` demethylated `MeHg` returned 1:1 to `IHg`; **elemental `Hg` residual `9.095 × 10⁻¹¹ g`**) reduces the receding-flood locally methylated `MeHg` share from **`95.29%` to `74.60%`** (`25.40%` boundary-imported). Approximately `20.7` percentage points of the `v1.8` claim came from unexported mobile `IHg`, while **`74.60%` genuine local production (`80.78%` in the 69.6-day 2017 mega-flood)** survives full elemental closure.
4. **Mallard `4 × 3` Origin × Bed-Contact Tensor (`Reviewer_#12`, [c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.json)):** Separating `Seaward_Boundary_Background` and counting bed cycles shows **`90.41%` of Storm 2 peak turbidity (`158.71 NTU`) actually rested on the bed** (`87.76%` settled once, `2.65%` settled/eroded `≥2` times; `7.52%` fresh Storm-2 river washload, `2.06%` suspended seaward background). Over **whole-storm integrated export**, **`51.62%` rested on the bed** vs **`48.38%` never settled** (`33.25%` Storm-2 washload + `14.85%` seaward tidal background).
5. **Newark Bay July 14 `7 m` & Hell Gate June 17/25 `10 m` `SF₆` (`Reviewer_#1, #14, #15, Additive_#43`, [c119](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c119_newark_jul14_and_hellgate_2003_layered_sf6.json)):** Moving Newark injection to the actual **July 14, 2002 north-end `7 m` release (`0.94 mol`)** with depth-cubed `H³` dispersion + coupled 2-layer baroclinic exchange achieves the best 11-day `1.2 m` surface transect RMSE (**`0.0758`** vs `0.0979` July 16 split control) and reproduces Caplow et al.'s surface-over-column enrichment (`c_s/c_bar = 1.189` vs `1.12 ± 0.10`), while paired conservative-tracer accounting reveals that 1D/2-layer Newark flushing (`λ_flush = 0.0713–0.0933 /d`) still trails Caplow's `0.13 ± 0.02 /d` (`Arthur Kill` `1/e` front `0.159 vs 1.60 km/d`). In Lower Hudson (`0–15 km` N of The Battery), the 3-layer diagnostic reproduces the observed **`2.08–2.14×` (`obs ~2.0×`) intermediate `5–9 m` pycnocline `SF₆` maximum**.
6. **Rotterdam `200 m` vs `750 m` × `P0` vs `P1` & Dutch Lakes Opposing Shores (`Reviewer_#8, #22, #28, Additive_#46b`, [c125](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c125_rotterdam_200m_p1_wind_port_matrix_and_dutch_lakes.json)):** Holding forcing, mixing, and `[-4.5, closed]` port split fixed on the August 1, 2022 WUR field campaign, **monotone `P1` beats `P0` on every grid** (`24-h moorings: 5.750 → 4.538 psu` on `750 m`, `6.655 → 5.663 psu` on `200 m`; `3,450-pt ship CTD: 6.286 → 5.994 psu` on `750 m`), whereas refining `dx` from `750 m` (`97` cells) to `200 m` (`362` cells) sharpens flood contrast (`7.171 → 6.276 psu`) **without improving overall mooring or ship RMSE** when `K_h = 22 m²/s` is held fixed. On IJsselmeer (Pia) and Markermeer (Henk), combining **actual head-blocked RWS sluice windows + wind setup + 2-compartment seiche dynamics** cuts simultaneous opposing-shore RMSE from **`19.79 → 1.29 cm`** (`99.9 vs 103.1 cm` peak tilt) and **`13.82 → 1.27 cm`** (`82.2 vs 85.9 cm` peak tilt).
7. **Carquinez Compound Slot (`Additive_#46a`, [c124](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c124_delta_reversal_sac2019_forks_suisun_phase_and_carquinez.json)) — A Critical Split Verdict:** Carving a `0.24 W` CUDEM compound bedrock slot with bed-shear exchange improves **dry-autumn Nov 2026** across Benicia upper (`7,050 → 6,273 µS/cm`), Benicia lower (`9,289 → 8,686 µS/cm`), and 4-inland stations (`2,348.5 → 2,179.1 µS/cm`), **but degrades post-AR Feb 2024 Benicia lower sensor from `5,872` to `17,656 µS/cm`** by trapping deep salt during high-flow stratification. It must **not** be promoted as a static geometry change.
8. **Clam & Mudflat Somatic Growth (`Reviewer_#17, #18, #37, Additive_#44`, [c123](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c123_clams_exposure_memory_paloalto_columbia_and_sturgeon.json)):** Crossing measured vs modeled dissolved and particulate selenium proves **particulate Se—not dissolved Se—causes 100% of the Stage-2 clam exposure gap** (`<0.01 µg/g` difference for `modDiss` vs `+1.10 µg/g` for `modPart`), while adding seasonal somatic growth dilution `(1/W) dW/dt` reproduces observed *Potamocorbula* seasonal harmonic amplitude (`4.64 vs 4.63 µg/g` at `4.1`; `4.75 vs 4.67 µg/g` at `8.1`) and cuts Palo Alto *Macoma* silver concentration RMSE by **`79.5%` (`12.16 → 2.49 µg/g` in 1987; `3.11 → 0.63 µg/g` in 2002)**.
9. **Missing-Input Uncertainty Across All Four Regions (`Reviewer_#41`, [c129](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c129_four_regions_input_uncertainty_and_cpu_pareto.json)):** Across 128 paired Latin-Hypercube draws per region, **`±2 h` release timing relative to tidal phase dominates arrival-time variance (`55.7–97.7%`)**, **`±18%` tributary discharge dominates peak concentration (`74.7–74.9%`) and exposure duration (`46.8–57.9%`)**, and **`±35%` initial tissue/bed burden accounts for `99.8%` of 14-day end-of-window tissue variance**.

---

## Complete 46-Experiment Verification Manifest (`Reviewer_#1..#42` + `Additive_#43..#46b`)

All 11 receipts were verified by [check_v19_46experiments.py](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/check_v19_46experiments.py) into [v190_master_46experiment_verification_manifest.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/v190_master_46experiment_verification_manifest.json):

| Campaign | Receipt File | Size (B) | SHA-256 Prefix | Wall (s) | Verified Experiment IDs |
| :--- | :--- | ---: | :--- | ---: | :--- |
| `C119` | [c119_newark_jul14_and_hellgate_2003_layered_sf6.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c119_newark_jul14_and_hellgate_2003_layered_sf6.json) | `20,253` | `58ce872ded3dee84` | `289.29` | `Reviewer_#1, #14, #15, Additive_#43` |
| `C120` | [c120_missouri_1966_1967_parcel_transverse_and_duwamish_1965.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c120_missouri_1966_1967_parcel_transverse_and_duwamish_1965.json) | `31,404` | `8ad456835fbd2c3e` | `214.07` | `Reviewer_#2, #3, #13, #19, #20` |
| `C121` | [c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.json) | `30,780` | `e80e6f80fef4223a` | `224.33` | `Reviewer_#4, #5, #12, #16, #39` |
| `C122` | [c122_oil_spills_cosco_dubaistar_valdez_and_dwh.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c122_oil_spills_cosco_dubaistar_valdez_and_dwh.json) | `34,108` | `9072f196a6ec5898` | `11.03` | `Reviewer_#9, #10, #11, #33, #40` |
| `C123` | [c123_clams_exposure_memory_paloalto_columbia_and_sturgeon.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c123_clams_exposure_memory_paloalto_columbia_and_sturgeon.json) | `27,367` | `79bd6ac073ae6d1a` | `0.44` | `Reviewer_#17, #18, #37, Additive_#44, #45` |
| `C124` | [c124_delta_reversal_sac2019_forks_suisun_phase_and_carquinez.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c124_delta_reversal_sac2019_forks_suisun_phase_and_carquinez.json) | `20,912` | `b992efe607938cc9` | `354.19` | `Reviewer_#6, #21, #27, Additive_#46a` |
| `C125` | [c125_rotterdam_200m_p1_wind_port_matrix_and_dutch_lakes.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c125_rotterdam_200m_p1_wind_port_matrix_and_dutch_lakes.json) | `21,301` | `9a72f0db873b3998` | `1,049.13` | `Reviewer_#8, #22, #28, Additive_#46b` |
| `C126` | [c126_columbia_firsthour_drifters_ny_ports_storms_and_dam_thermal.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c126_columbia_firsthour_drifters_ny_ports_storms_and_dam_thermal.json) | `49,746` | `49f6a8887f014db9` | `66.99` | `Reviewer_#7, #25, #26, #29, #30` |
| `C127` | [c127_six_watershed_contaminant_mechanisms.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c127_six_watershed_contaminant_mechanisms.json) | `28,666` | `a8ad0d88ca94a6f0` | `9.00` | `Reviewer_#31, #32, #34, #35, #36, #38` |
| `C128` | [c128_four_regions_travel_time_maps_and_superposition.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c128_four_regions_travel_time_maps_and_superposition.json) | `92,776` | `6a8b5d36534e74b3` | `83.95` | `Reviewer_#23, #24` |
| `C129` | [c129_four_regions_input_uncertainty_and_cpu_pareto.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/evidence/c129_four_regions_input_uncertainty_and_cpu_pareto.json) | `17,346` | `76dc994569380cd8` | `133.21` | `Reviewer_#41, #42` |

---

## Group I — Primary-Source Rescores, Mass-Closure Audits & Historical Tracer Replays (`C119`, `C120`, `C121`)

### 1. Lake 658 Isotope Mercury Recovery & 16 Verbatim Pike Recaptures (`Reviewer_#4, #16`, [run_c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.py))

All five official *Nature* 601:74–78 (`PMC8732272`, Blanchfield et al. 2022) supplementary Source Data workbooks (`MOESM3_ESM.xlsx`..`MOESM7_ESM.xlsx`) were parsed verbatim into [blanchfield2022_lake658_nature_moesm3_to_7_verbatim.json](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/source_data/blanchfield2022_lake658_nature_moesm3_to_7_verbatim.json) with SHA-256 verification (`MOESM3: 35ca69fd..`, `MOESM4: 0393d705..`, `MOESM5: 844c56d4..`, `MOESM6: 18867eee..`, `MOESM7: d7d2f98c..`). `C113`'s embedded lake-trout series (`17.21 ng/g`) is permanently retired.

All models were fit strictly on `2001–2007` isotope-addition prey histories (`MOESM3`) and frozen across the 8-year recovery holdout (`2008–2015`):

| Species & Sampling Operator (`2008–2015` Holdout) | Model Architecture | Addition RMSE (`2002–07`, `ng/g`) | 8-Yr Recovery RMSE (`2008–15`, `ng/g`) | 8-Yr Recovery Mean Bias (`ng/g`) | `2007 → 2015` Decline (`Mod` vs `Obs`) |
| :--- | :--- | ---: | ---: | ---: | :---: |
| **Northern Pike (`475 mm` ANCOVA std.)** | `M1` Single-Pool | `23.47` | `234.59` | `+223.02` | `-21.6%` vs `76.0%` |
| **Northern Pike (`475 mm` ANCOVA std.)** | `M2` Two-Pool (`fast + slow`) | `24.55` | `229.27` | `+217.41` | `-21.4%` vs `76.0%` |
| **Northern Pike (`475 mm` ANCOVA std.)** | **`M3` Age-Cohort (`475 mm` operator)** | `52.36` | **`26.84`** | **`-24.14`** | **`80.1%` vs `76.0%`** |
| **Northern Pike (Unstandardized adult mean)** | `M3` Age-Cohort (all-adult mean) | `52.39` | `66.06` | `+60.35` | `71.6%` vs `76.0%` |
| **Lake Whitefish (`535 mm` ANCOVA std.)** | **`M1` Single-Pool** | `5.73` | **`26.45`** | **`+22.40`** | `9.2%` vs `38.0%` |
| **Lake Whitefish (`535 mm` ANCOVA std.)** | `M2` Two-Pool (`fast + slow`) | `4.82` | `46.09` | `+39.85` | `-30.2%` vs `38.0%` |
| **Lake Whitefish (`535 mm` ANCOVA std.)** | `M3` Age-Cohort (`535 mm` operator) | `6.14` | `45.54` | `+41.78` | `-13.8%` vs `38.0%` |

* **Individual vs. Population Discrimination (`Reviewer_#16`, Verbatim `16` Recaptured Pike, `29` Post-2007 Events in `MOESM5`):** Across the `16` tagged northern pike (`ELA658_NP_01`..`ELA658_NP_16`), observed post-2007 total body-burden ratio `B(t)/B(2007)` had a **median of `1.104` and mean of `1.381`** even while the `475 mm` population concentration fell to `0.24×` (`-76.0%`). Age-cohort `M3` predicts sustained individual body-burden retention (`median 2.057`, `growth-diluted concentration ratio 0.97–1.51×`) alongside the `26.84 ng/g` population decline, whereas non-cohort `M2` predicts individual burden clearance below `1.0` (`median 0.700` under `2001–07` fit; `0.691` under forced fast clearance).
* **Open Whitefish Discrepancy Flagged for Next Batch:** Matching the `475 mm` sampling rule solved Northern Pike (`26.84 ng/g`), but slow-growing `535 mm` Lake Whitefish remains positively biased across `2008–2015` (`+22.4` to `+41.8 ng/g`, e.g., `2008: 103.5–110.8 vs 76.14 ng/g`) because benthic prey (`MOESM3` amphipod/chironomid) retains higher spike MeHg than pelagic zooplankton/littoral fish prey unless whitefish diet shifts or post-spawning growth/clearance is modeled explicitly.

---

### 2. Yolo Bypass Whole-Mercury Elemental Closure & 2017 vs. 2024 Transfer (`Reviewer_#5, #39`, [run_c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.py))

| Floodplain Arm & Event | Wet Duration `>45 km²` (`d`) | Max Area (`km²`) | Inlet `IHg` (`g`) | Outlet Exported `IHg` (`g`) | Final `IHg_sed` (`g`) | Outlet `MeHg` (`g`) | Demeth `MeHg→IHg` (`g`) | Elemental `Hg` Residual (`g`) | Surviving Local `MeHg` Share |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `2024` Unclosed Control (`C117` style, no `IHg` outflow) | `35.75` | `240.0` | `41,023.74` | `0.00` | `56.00` | `9,769.70` | `515.88` | `7.28 × 10⁻¹¹` | `95.29%` |
| **`2024` Closed Elemental `Hg` + `IHg_sed` Partition** | **`38.60`** | **`179.2`** | **`16,494.19`** | **`11,998.49`** | **`3,115.83`** | **`1,079.50`** | **`53.63`** | **`9.10 × 10⁻¹¹`** | **`74.60%`** (`25.40%` imported) |
| **`2017` Mega-Flood (`5,635 m³/s` peak, frozen chemistry)** | **`69.64`** | **`240.0`** | **`148,452.49`** | **`125,702.43`** | **`13,097.81`** | **`9,938.23`** | **`326.06`** | **`2.33 × 10⁻¹⁰`** | **`80.78%`** (`19.22%` imported) |

---

### 3. Mallard Cohesive Sediment `4 × 3` Arrival-Origin × Bed-History Tensor (`Reviewer_#12`, [run_c121](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c121_lake658_verbatim_yolo_elemental_2017_2024_and_mallard_bed.py))

| Sediment Arrival Origin | Storm 2 Peak (`158.71 NTU`): Never Settled | Storm 2 Peak: Settled Once | Storm 2 Peak: Settled `≥2×` | **Peak Row Total** | Whole-Storm Export: Never Settled | Whole-Storm Export: Settled Once | Whole-Storm Export: Settled `≥2×` | **Whole-Storm Row Total** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Pre-Storm 1 Initial Estuary Inventory` | `0.00%` | `85.86%` | `2.47%` | **`88.34%`** | `0.00%` | `32.80%` | `12.08%` | **`44.88%`** |
| `Storm 1 (Jan 18–31) River Import` | `0.00%` | `0.86%` | `0.07%` | **`0.93%`** | `0.29%` | `1.85%` | `0.45%` | **`2.58%`** |
| `Storm 2 (Feb 1–18) River Import` | `7.52%` | `0.40%` | `0.00%` | **`7.93%`** | `33.25%` | `1.97%` | `0.24%` | **`35.46%`** |
| `Seaward Boundary Tidal Background` | `2.06%` | `0.64%` | `0.10%` | **`2.80%`** | `14.85%` | `1.77%` | `0.46%` | **`17.08%`** |
| **Deposition-History Column Totals** | **`9.59%`** | **`87.76%`** | **`2.65%`** | **`90.41%` on bed** | **`48.38%`** | **`38.38%`** | **`13.23%`** | **`51.62%` on bed** |

---

### 4. Newark Bay July 14, 2002 `7 m` & Hell Gate June 2003 `10 m` `SF₆` (`Reviewer_#1, #14, #15, Additive_#43`, [run_c119](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c119_newark_jul14_and_hellgate_2003_layered_sf6.py))

#### A. Newark Bay July 14, 2002 (`0.94 mol` @ `7.0 m` North End) vs. July 16 Control + Paired Conservative/Volatile Split (`Battery RMSE = 0.0981 m`)

| Newark Arm | `1.2 m` 11-d Transect RMSE | `λ_total` (`/d`, obs `0.29±0.03`) | `λ_flush` (`/d`, obs `0.13±0.02`) | `λ_gas` (`/d`, obs `0.17±0.01`) | `c_1.2m / c_bar` (obs `1.12±0.10`) | `dc/dz` (`/m`, obs `-0.024±0.020`) | Kills Split (`KVK / AK`) | Arthur Kill Front (`km/d`, obs `1.60`) | Hackensack Peak Retention |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | ---: |
| `C106` Control (Jul 16 N+S split, baroclinic 1D) | `0.0979` | `0.2731` | `0.0964` | `0.1767` | `1.000` | `0.000` | `98.2% / 1.8%` | `0.264` | `17.06%` |
| Jul 14 North `7 m` (`const K = 25` 1D) | `0.1129` | `0.1792` | `0.0457` | `0.1335` | `1.000` | `0.000` | `97.4% / 2.6%` | `0.000` | `6.35%` |
| Jul 14 North `7 m` (`tidal shear 60` 1D) | `0.1039` | `0.1882` | `0.0505` | `0.1377` | `1.000` | `0.000` | `97.5% / 2.5%` | `0.000` | `7.98%` |
| Jul 14 North `7 m` (`baroclinic step 420` 1D) | `0.0875` | `0.2462` | `0.0933` | `0.1528` | `1.000` | `0.000` | `98.4% / 1.6%` | `0.152` | `11.63%` |
| Jul 14 North `7 m` (`depth-cubed H³` 1D) | `0.0975` | `0.2137` | `0.0713` | `0.1423` | `1.000` | `0.000` | `97.8% / 2.2%` | `0.159` | `8.92%` |
| **Jul 14 North `7 m` (`H³ + coupled 2-layer`, `Additive_#43a`)** | **`0.0758`** | **`0.2333`** | `0.0713` | **`0.1623`** | **`1.189`** | **`-0.0497`** | `97.9% / 2.1%` | `0.159` | `8.92%` |

> [!NOTE]
> **Compensating-Error Check Caught by `Reviewer_#14`:** All Newark arms close mass to `<2.5 × 10⁻⁹ mol`, and the coupled 2-layer `H³` arm improves `1.2 m` surface transect RMSE by `22.6%` (`0.0979 → 0.0758`) while matching `λ_gas` (`0.1623 vs 0.17 ± 0.01 /d`) and surface enrichment (`1.189 vs 1.12 ± 0.10`). However, conservative flushing `λ_flush = 0.0713–0.0933 /d` remains below Caplow's `0.13 ± 0.02 /d` and `97.8–98.4%` of Kills export exits via Kill Van Kull while Arthur Kill front propagation is `0.16 vs 1.60 km/d` — identifying southward Arthur Kill tidal-pumping/baroclinic exchange at Shooters Island as a concrete target for Batch 2.

#### B. Hell Gate June 17 (`SBF`) & June 25 (`SBE`), 2003 `10 m` Replays + Lower Hudson 3-Layer Pycnocline + Brooklyn Bridge `±6 h` Demo (`Battery RMSE = 0.0734 m`)

* **Opposite-Slack Asymmetry (`Reviewer_#15`):** Releasing at `10 m` opposite Sunken Meadow on **June 17 (`SBF`, northward flood)** routes `99.7%` toward Long Island Sound (`Day 4 ER remaining: 3.22%` in 3-layer vs `0.56%` 1D, `obs 13%`; `Harlem Days 1–4: 19.8, 40.7, 27.7, 11.9 fmol/L` vs `4.7–6.5` in 1D, `obs 77–440 fmol/L`), whereas **June 25 (`SBE`, southward ebb)** sends a massive pulse down the Lower East River and into the Harlem River (`3-layer Harlem Days 1–4: 6,300 → 3,884 → 2,452 → 1,428 fmol/L`, matching the monotonic decay shape of Caplow's `2,700 → 1,850 → 1,210 → 820 fmol/L` within `~1.7–2.3×`).
* **Lower Hudson 3-Layer Pycnocline Peak (`Additive_#43b`):** In both injections, the 3-layer Hudson block (`L0` surface `1.2 m`, `L1` intermediate pycnocline `5–9 m` at `16–22 psu`, `L2` deep wedge `12 m`) reproduces Caplow et al.'s intermediate `SF₆` maximum (`June 17: 9.6 fmol/L` at `5–9 m` vs `4.3` surface / `4.9` bottom = **`2.08×` ratio vs observed `2.0×`**; `June 25: 6,151 fmol/L` vs `2,674` surface / `3,081` bottom = **`2.14×`**).
* **Separate Public Brooklyn Bridge `±6 h` Twin Demo:** Peak northward flood sends **`57.86%` to Long Island Sound / `10.65%` to Upper Bay**, whereas releasing `+6 h` later on southward ebb sends **`21.81%` to Long Island Sound / `14.08%` to Upper Bay** (`0.35–0.41%` via Harlem River).

---

### 5. Missouri River 1966–1967 & Green–Duwamish 1965 (`Reviewer_#2, #3, #13, #19, #20`, [run_c120](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c120_missouri_1966_1967_parcel_transverse_and_duwamish_1965.py))

#### A. `Reviewer_#3` — Missouri 1967 `2 × 2` Parcel Sampling Quadrature vs. Window Renormalization

| Storage Setting | Injection Weighting (`Omaha Δt ∈ [16.5, 124.0 min]`) | Arrival Windowing | Plattsmouth 19-Pt RMSE (`ppb`) | `10–90%` Passage Width (`h`, obs `7.764`) | Late-Tail Mass `>46 h` (`%`, obs `11.99%`) | Parcels `>68 h` Clipped |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `β = 0` (Zero storage) | Concentration `C_i` only (`C112` released) | `[33, 68 h]` renormalized | `0.2039` | `6.310` | `5.52%` | `0 (0.0%)` |
| `β = 0` (Zero storage) | Concentration `C_i` only | Untruncated exact mass | `0.2039` | `6.310` | `5.52%` | `0 (0.0%)` |
| **`β = 0` (Zero storage)** | **Flux quadrature `Q · C_i · Δt_i`** | `[33, 68 h]` or Untruncated | **`0.0995` (`-51.2%`)** | **`6.867`** | **`8.88%`** | **`0 (0.0%)`** |
| `β = 0.045` (Bank storage) | Concentration `C_i` only | `[33, 68 h]` or Untruncated | `0.1776` | `6.611` | `6.17%` | `0 (0.0%)` |
| **`β = 0.045` (Bank storage)** | **Flux quadrature `Q · C_i · Δt_i`** | `[33, 68 h]` or Untruncated | **`0.0869` (`-57.4%`)** | **`7.108`** | **`9.38%`** | **`0 (0.0%)`** |

#### B. `Reviewer_#2` & `Reviewer_#19` — Missouri 1967 Grid × Storage Matrix (`2,000 m → 25 m`) & Blair 10-Section Transverse Carry-Forward

* **Grid Convergence (`Reviewer_#2`):** Across `dx ∈ {2000, 500, 100, 25 m}`, implicit CN-TVD converges cleanly (`mass_closure_rel_err ≤ 6.8 × 10⁻⁹` at `25 m`, `≤ 3.1 × 10⁻¹³` at `≥100 m`). At `25 m`, `zero_storage` scores `0.0980 ppb` (`8.77%` late tail, skewness `0.975`), `bank_dike_storage_fast (β = 0.048)` scores **`0.0838 ppb`** (`0.0768 ppb` at `2,000 m`, `9.62–10.24%` tail), and `slow_transient_exchange (β = 0.078, α = 3.8e-5 /s)` cuts the **9-point late-tail RMSE in half (`0.0155 → 0.0113 ppb` at `25 m`; `0.0081 ppb` at `2,000 m`)** and lifts skewness to **`1.812` (vs observed `2.093`)**.
* **Transverse Discrimination (`Reviewer_#19`):** Fitting on Blair transverse sections `1–5` and scoring held-out sections `6–10` + carrying the implied `K` and storage untouched into Omaha→Plattsmouth:
  * `A` Elder straight shear only: Held-out Sec `6–10` RMSE `1.6227 ppb` (opp. bank `1.7897 ppb`, centroid MAE `82.8 ft`) → Plattsmouth `0.1073 ppb`.
  * `B` High 1D tail fit without bend drift: Sec `6–10` RMSE `1.0922 ppb` (centroid MAE `77.4 ft`) → Plattsmouth `0.0991 ppb`.
  * `C` Deng bend secondary drift without dike pockets: Sec `6–10` RMSE `0.8488 ppb` (centroid MAE `37.9 ft`) → Plattsmouth `0.1228 ppb` (`6.64 h` width — too narrow!).
  * **`D` Bend drift + dike/bank pockets (`ε_t = 0.127 m²/s, β = 0.048`):** Held-out Sec `6–10` RMSE **`0.6769 ppb`** (opp. bank **`0.7832 ppb`**, centroid MAE **`30.2 ft`**) → **Plattsmouth `0.0719 ppb` (`7.552 h` width vs `7.764 h` observed)**!

#### C. `Reviewer_#13` — Missouri Oct 4 & Dec 6, 1966 Orthogonal `2 × 2` (`Roughness Regime × Rhodamine BA vs. WT`)

| 1966 Study | Hydraulic Roughness Arm | Dye Sorption Arm (`Carlston 1969: BA in both`) | Omaha `t_50` (`Mod` vs `Obs`, `h`) | Plattsmouth `t_50` (`Mod` vs `Obs`, `h`) | Omaha Recovery (`Mod` vs `Obs`) | Plattsmouth Recovery (`Mod` vs `Obs`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Oct 4, 1966** (`31,600 cfs`, dune bed) | `1967` plane-bed (`n = 0.0155`) | Assumed `WT` (`0.042 /d`) | `31.97` vs `38.4` (`-6.43`) | `38.90` vs `47.2` (`-8.30`) | `94.6%` vs `74.0%` | `93.4%` vs `69.5%` |
| **Oct 4, 1966** (`31,600 cfs`, dune bed) | `1967` plane-bed (`n = 0.0155`) | **Historical `BA` (`0.168 /d`)** | `31.95` vs `38.4` (`-6.45`) | `38.87` vs `47.2` (`-8.33`) | `80.0%` vs `74.0%` | `76.2%` vs `69.5%` |
| **Oct 4, 1966** (`31,600 cfs`, dune bed) | **`1966` dune-bed (`n = 0.0238`)** | Assumed `WT` (`0.042 /d`) | `41.28` vs `38.4` (`+2.88`) | `50.24` vs `47.2` (`+3.04`) | `93.1%` vs `74.0%` | `91.6%` vs `69.5%` |
| **Oct 4, 1966** (`31,600 cfs`, dune bed) | **`1966` dune-bed (`n = 0.0238`)** | **Historical `BA` (`0.168 /d`)** | **`41.26` vs `38.4` (`+2.86`)** | **`50.21` vs `47.2` (`+3.01`)** | **`75.0%` vs `74.0%`** | **`70.4%` vs `69.5%`** |
| **Dec 6, 1966** (`15,200 cfs`, winter low) | `1967` plane-bed (`n = 0.0155`) | Assumed `WT` (`0.042 /d`) | `39.58` vs `49.8` (`-10.22`) | `48.16` vs `61.2` (`-13.04`) | `93.3%` vs `76.5%` | `91.9%` vs `72.0%` |
| **Dec 6, 1966** (`15,200 cfs`, winter low) | **`1966` low-water (`n = 0.0206`)** | Assumed `WT` (`0.042 /d`) | `46.90` vs `49.8` (`-2.90`) | `57.08` vs `61.2` (`-4.12`) | `92.1%` vs `76.5%` | `90.5%` vs `72.0%` |
| **Dec 6, 1966** (`15,200 cfs`, winter low) | **`1966` low-water (`n = 0.0206`)** | **Historical `BA` (`0.168 /d`)** | **`46.87` vs `49.8` (`-2.93`)** | **`57.04` vs `61.2` (`-4.16`)** | **`72.1%` vs `76.5%`** | **`67.1%` vs `72.0%`** |

#### D. `Reviewer_#20` — Green–Duwamish 1965 (`USGS PP 582-A`) Full Suite

* **Aug 31, 1965 8-Station Lateral Profile (`65..135 ft`):** Reproduces `42.7 min` bank-to-thalweg arrival spread (`306.8 min` thalweg vs `349.4 min` inner bank); pure uniform-bend transverse integral gives `39.2 ft²/s` vs `PP 582-A`'s streamtube/measured `70–91 ft²/s`, confirming Fischer's point that alternating bend reversals + bank pockets supply half the effective reach dispersion.
* **Aug 17, 1965 Aerial Plume Frames (`08:04, 08:19, 09:27`) & `11:20` Quiet Bank Pockets:** Centroid positions track `2,062 vs 1,820 ft` (`19 min`), `3,623 vs 3,290 ft` (`34 min`), and `10,635 vs 9,850 ft` (`102 min`), transitioning from cleared-center bank tails to **`11.19×` (`obs ~10.0×`) quiet bank-pocket concentration enrichment over the main channel at `11:20`**.
* **Aug 3–4, 1965 Cherry Street Tidal Reversal vs. Unidirectional Control:** Unidirectional routing produces only `1` downstream passage at Cherry Street (`10.23 h`), whereas reversing tidal flow produces return and final-ebb passages (`10.23 h` and `14.58 h` vs observed `8.4, 11.8, 15.6 h` triple-peak schedule; `1` clean falling-tide passage on Sep 9 at `12.52 h`).

---

## Group II — Oil Spills Across Scales, Substrates & Blind Cross-Spill Transfer (`C122`)

### 1. *T/V Dubai Star* (Oct–Dec 2009) — Frozen *Cosco* Transfer & Actual OEHHA Sampling Dates (`Reviewer_#9`, [run_c122](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c122_oil_spills_cosco_dubaistar_valdez_and_dwh.py))

| Current Forcing Arm (Frozen *Cosco* Parameters) | Shoreline First-Contact MAE (`h`) | Oakland Middle Harbor Ref (`kg`, obs `0`) | Matched Non-Timber Visits (`Oct 30–Dec 1`) | Non-Timber Mussel RMSE (`µg/g dry`) | Crown Beach (`Nov 5, 13, 20, 30` `Mod` vs `Obs`) | Ballena Washed-Up Timber (`Nov 5, 13` `Obs` vs `Mod` / Alkylated Share) |
| :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| **Regional SF Bay Current Field** | **`5.88`** (`-30.8%`) | **`0.0`** | `22` (`5` rounds) | **`1.470`** | `3.32, 3.07, 2.31, 1.50` vs `6.85, 4.15, 2.75, 1.28` | `Obs: 8.90, 8.45 µg/g (16% alkyl)` vs `Mod: 0.56, 0.50 (65% alkyl)` — **flagged pyrogenic** |
| Stage-Derived `dz/dt` Proxy | `8.50` | `2.5` (false hit) | `22` (`5` rounds) | `1.506` | `3.83, 3.57, 2.68, 1.73` vs `6.85, 4.15, 2.75, 1.28` | `Obs: 8.90, 8.45 µg/g (16% alkyl)` vs `Mod: 0.48, 0.42 (59% alkyl)` |

### 2. *Cosco Busan* Nov 2007 `2 × 2 × 2` Landfall (`Reviewer_#10`) & Jan 2008 Identical Dec Inventory (`Reviewer_#11`)

* **November 2007 East Bay Landfall (`Reviewer_#10`):** Without resolved currents (`resolvedCurr_0`), every wind/Stokes combination strands **`0.0 kg` at Stege Marsh / Pt. Isabel**. Activating **resolved Bay currents + wind (`resolvedCurr_1 × wind_1 × stokes_0`)** hits **both Albany/Fleming Pt. (`1,904 kg` at `21.25 h`) and Stege/Pt. Isabel (`868 kg` at `22.50 h`)** alongside Berkeley/Emeryville (`2,100 kg` at `14.25 h`), achieving **`3.56 h` first-contact MAE**, `5/7` oiled sectors hit, and **`0/3` false positives** on surveyed-clean sectors.
* **January 2008 Storm from Identical Dec 20 Shoreline Inventory (`Reviewer_#11` — Important Negative/Falsifying Result):** Giving all three shoreline mechanisms identical Dec 20 site masses (`920 kg` Berkeley, `740 kg` Albany/Stege, `510 kg` Yerba Buena, `360 kg` Oakland inner lee, `12/4 kg` clean refs):
  * `constant_washoff` + episodic storm shear pulse: **`0.497 µg/g` `ΔPAH` RMSE** (`6/6` rebound/depuration sign matches; Berkeley `+1.01 vs +1.70 µg/g`, Albany/Stege `+0.77 vs +1.25 µg/g`, sheltered Oakland lee `-0.09 vs -0.65 µg/g`).
  * `single_pool_wave_shear`: `0.624 µg/g` `ΔPAH` RMSE (`5/6` sign matches; Oakland lee `-0.33 vs -0.65 µg/g`).
  * `two_pool_surface_plus_subsurface` (with multi-year cobble burial share): **`1.573 µg/g` `ΔPAH` RMSE (`3/6` sign matches)** — sequestering oil rapidly into the deep subsurface pool starved the Jan 4–8 storm of wave-accessible oil (`22.1 kg` released vs `72.7–87.6 kg`), predicting `-0.99 µg/g` depuration instead of `+1.70 µg/g` rebound! Multi-year cobble armoring (`Valdez`) and 60-day riprap storm washout (`Cosco`) therefore require substrate-specific surface/subsurface partition fractions rather than one universal burial split.

### 3. *Exxon Valdez* (`Reviewer_#33`) & *Deepwater Horizon* (`Reviewer_#40`)

* **Exxon Valdez (`1989–1992`, Withheld Knight, Smith & Latouche Islands):** Two-pool surface + subsurface cobble storage cuts withheld-island remaining-oil RMSE by **`75.4%` (`0.0804 → 0.0198`)** across armored boulder/cobble (`0.0971 → 0.0223`), sheltered pebble/gravel (`0.0781 → 0.0185`), and exposed bedrock (`0.0468 → 0.0161`).
* **Deepwater Horizon (`May–June 2010`, Offshore Scope Boundary):** 2D surface wind + Stokes + spreading captures the NNE shelf drift direction (`44.52 km` 30-d centroid RMSE) and `72.0%` surface disappearance, while quantifying the **`82.3 km` opposite-quadrant divergence** from the `1,100 m` WSW deepwater intrusion (`(-42, -26) km` vs `(+82, +118) km`), establishing Sturgeon's explicit `<100 m` coastal/estuarine surface-slick scope boundary.

---

## Group III — Benthic & Food-Web Bioaccumulation (`C123`)

### 1. North Bay *Potamocorbula* `2 × 2` Exposure × Uptake + Somatic Growth (`Reviewer_#17, Additive_#44`, [run_c123](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c123_clams_exposure_memory_paloalto_columbia_and_sturgeon.py))

Station joins verified explicitly: **Suisun `4.1` water ↔ `4.1` clam (`0.38 km` separation)**; **Carquinez `6.1` water ↔ `8.1` Crockett/Eckley clam (`6.95 km` separation)**. Initialized from `t_0` January sample and scored strictly on the `11` subsequent monthly samples:

| Exposure × Biokinetic Arm | Suisun `4.1` Post-`t0` RMSE (`µg/g`) | Suisun `4.1` Seasonal Amp (`Mod` vs `Obs 4.63`) | Carquinez `8.1` Post-`t0` RMSE (`µg/g`) | Carquinez `8.1` Seasonal Amp (`Mod` vs `Obs 4.67`) | Peak DOY Error (`4.1 / 8.1`, `d`) |
| :--- | ---: | :---: | ---: | :---: | :---: |
| `measDiss × measPart` (`IR = 0.24`, old 1-g clam) | `7.673` | `1.55` | `8.714` | `1.75` | `+83.6 / +93.4` |
| `measDiss × measPart` (`IR = 0.68`, no growth) | `2.773` | `3.61` | `3.425` | `3.64` | `+22.4 / +25.7` |
| `modDiss × measPart` (`IR = 0.68`, no growth) | `2.764` | `3.53` | `3.415` | `3.57` | `+21.8 / +25.3` |
| `measDiss × modPart` (`IR = 0.68`, no growth) | `3.871` | `2.43` | `4.549` | `2.43` | `+27.8 / +32.8` |
| `modDiss × modPart` (`IR = 0.68`, no growth) | `3.877` | `2.34` | `4.549` | `2.36` | `+27.2 / +32.5` |
| **`measDiss × measPart` (`IR = 0.68` + Somatic Growth `Additive_#44`)** | **`2.603`** | **`4.64`** | **`3.258`** | **`4.75`** | `+23.8 / +26.5` |
| `modDiss × modPart` (`IR = 0.68` + Somatic Growth `Additive_#44`) | `3.590` | `3.30` | `4.282` | `3.39` | `+27.7 / +31.5` |
| RMP Particulate Digestion Method Offset (`-12%`) | `3.416` | `4.04` | `4.154` | `4.12` | `+27.6 / +30.8` |

### 2. Physiological Memory (`Reviewer_#18`), Palo Alto Silver & Columbia Food Web (`Reviewer_#37`), and White Sturgeon (`Additive_#45`)

* **Clam Multi-Year Memory (`Reviewer_#18`, `4.0 vs 24.0 µg/g` across `16` `(k_e, IR)` cells):** Convergence time below field composite SD (`0.85 µg/g`) is **100% invariant to `IR`** and governed solely by `k_e(T)`: **`246 d` (`k_e = 0.015`)**, **`182 d` (`0.022`)**, **`147 d` (`0.029`, `77.57%` of initial gap remaining at `14 d`)**, and **`102 d` (`0.045`)**.
* **Palo Alto Mudflat *Macoma petalum* Silver (`Reviewer_#37`):** Adding seasonal somatic growth cuts tissue concentration RMSE by **`79.5%`** in both the high-load `1987` era (`12.16 → 2.49 µg/g`, seasonal max/min `2.93× vs obs 2.91×`, animal burden CV `6.1% vs obs 2.7%`) and post-treatment `2002` era (`3.11 → 0.63 µg/g`, max/min `2.93× vs obs 2.95×`).
* **Lower Columbia 2010 Food-Web Pathway (`Reviewer_#37`):** Dietary assimilation (`AE · IR · C_food`) cuts *Corbicula* RMSE from `11.62 ng/g` (water-only `k_u`) to **`3.54 ng/g`** and largescale sucker liver RMSE from `62.90` to **`7.97 ng/g`** across Skamania (`RM 140`), Columbia City (`RM 83`), and Longview (`RM 66`).
* **Dynamic `1995–2020` *Potamocorbula* → Age-Structured White Sturgeon (`Additive_#45`):** Stationary Suisun clam-specialist foraging reproduces SFEI white sturgeon muscle selenium across all four epochs (`1995–98: 13.27 vs 15.4`, `2002–06: 8.55 vs 9.8`, `2014–16 drought: 10.68 vs 11.9`, `2018–20: 8.32 vs 9.4 µg/g dry`; **`1.481 µg/g` RMSE** vs `4.616 µg/g` for diluted migratory mixed-diet foraging).

---

## Group IV — Regional Estuaries, Straits, Lakes & Reservoir Thermal Physics (`C124`, `C125`, `C126`)

### 1. Sacramento 2019 EchoWater Forks (`Reviewer_#6`), Delta Reversal Numerics (`Reviewer_#21`), Suisun Phase (`Reviewer_#27`) & Carquinez Red #1 (`Additive_#46a`, [run_c124](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c124_delta_reversal_sac2019_forks_suisun_phase_and_carquinez.py))

* **Sacramento Sept 2019 48-h Shutdown Across All 6 Waterways & USGS Boat Clock (`Reviewer_#6`):** Boat-route conductance RMSE is **`7.97 µS/cm`** (`NH₄⁺` RMSE `0.1285 mg-N/L`). Mainstem Walnut Grove (`21.75 vs 21.5 h`, `-9.28 vs -9.4 µS/cm`) and Delta Cross Channel (`20.92 vs 20.5 h`, `-9.64 vs -9.2 µS/cm`) match within `<30 min`, while exposing late modeled arrival in Georgiana Slough (`33.92 vs 28.0 h`), North/South Fork Mokelumne (`33.67 vs 31.5 h`; `39.25 vs 35.0 h`), and Rio Vista (`62.0 vs 48.5 h`).
* **Delta Tidal-Reversal Numerical vs. Physical Dispersion (`Reviewer_#21`):** Coarse `upwind` (`dx = 1,000–2,000 m`) forces calibrated `K_phys` down to `5.0 m²/s` (`trough width 49.67–49.75 h` vs converged `47.96 h`), whereas `tvd-van-leer` at `dx = 500 m, dt = 300 s` eliminates spurious reversal spreading (`K_num = 0.0 m²/s`) and recovers the exact **`48.0 m²/s`** physical dispersion (`47.92 h` trough width).
* **Suisun Aug 2018 Gate Timing vs. Tidal Phase Shift (`Reviewer_#27`):**

| Suisun Aug 2018 SMSCG Arm | Net East→West Freshwater (`10⁶ m³`) | Mean Gate Flow (`m³/s`) | Belden's Clean Habitat `<8,000 µS/cm` (`d`) | National Steel `<8,000 µS/cm` (`d`) | Belden's Full-Window RMSE (`µS/cm`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **`A` Dated SMSCG (Ebb-open / Flood-closed)** | **`+212.21`** | **`+68.22`** | **`16.66`** | **`30.84`** | **`3,229.8`** |
| `B` Open Gates Control | `-4.72` | `-1.52` | `0.00` | `4.39` | `7,049.4` |
| `C` Wrong Tidal Phase (`+6.21 h` shift — Flood-open!) | **`-160.20`** | **`-51.50`** | `0.31` | `10.25` | `5,672.6` |
| `D` Delayed `+12.42 h` (`1 M₂` cycle — phase preserved) | `+210.79` | `+67.76` | `19.91` | `36.00` | `3,196.3` |

* **Carquinez Compound Bedrock Slot (`Additive_#46a` — Red Scorecard #1):**

| Carquinez Geometry / Mixing Arm | Nov 2026 Benicia Upper RMSE (`µS/cm`) | Nov 2026 Benicia Lower RMSE (`µS/cm`) | Nov 2026 4-Inland Mean (`µS/cm`) | Feb 2024 Post-AR Benicia Upper (`µS/cm`) | Feb 2024 Post-AR Benicia Lower (`µS/cm`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Rectangular Carquinez Baseline | `7,049.7` | `9,289.3` | `2,348.5` | **`5,726.3`** | **`5,871.9`** |
| Compound CUDEM Slot (`0.24 W`) | `7,296.8` | `9,766.1` | `2,265.3` | `6,274.1` | `16,688.1` |
| **Compound CUDEM Slot + Bed-Shear Exchange** | **`6,272.9`** | **`8,686.0`** | **`2,179.1`** | `5,848.5` | `17,656.1` (traps AR salt) |

---

### 2. Rotterdam `200 m` vs. `750 m` × `P0/P1` (`Reviewer_#8`), Wind × Port 3-Regime Matrix (`Reviewer_#22, Additive_#46b`) & Dutch Lakes (`Reviewer_#28`, [run_c125](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c125_rotterdam_200m_p1_wind_port_matrix_and_dutch_lakes.py))

#### A. Rotterdam Aug 1, 2022 WUR Ship CTD (`3,450 pts`) & 24-h Moorings (`Reviewer_#8`)

| Grid `dx` (`Cells`) | Vertical Profile | Ship 3,450-Pt RMSE (`psu`) | Halocline Depth MAE (`m`) | 24-h Moorings All RMSE (`psu`) | Flood Contrast RMSE (`psu`) | Ebb Contrast RMSE (`psu`) | Wedge `2/5 psu` Toe (`Mod` vs `Obs`, `km`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| `750 m` (`97` cells) | `P0` Piecewise-Constant | `6.286` | `1.584` | `5.750` | `10.223` | `10.501` | `13.79` vs `13.79` |
| **`750 m` (`97` cells)** | **`P1` Monotone Profile** | **`5.994`** | **`1.123`** | **`4.538`** | `7.171` | **`7.958`** | **`13.79` vs `13.79`** |
| `200 m` (`362` cells) | `P0` Piecewise-Constant | `6.601` | `1.295` | `6.655` | `8.876` | `11.764` | `13.79` vs `13.79` |
| `200 m` (`362` cells) | `P1` Monotone Profile | `6.238` | `1.259` | `5.663` | **`6.276`** | `8.428` | `13.79` vs `13.79` |

#### B. Rotterdam Wind Mixing × Deep River-Port Split + `Ri_{12}` Shear Across 3 Climate Regimes (`Reviewer_#22, Additive_#46b`)

* **Open `[-3.5, -6.75]` vs. Closed `[-4.5, closed]` Deep Port:** Opening the deep inland port consistently lowers **Lekhaven `-7.0 m`** RMSE across all three regimes (`Oct 2022 drought: 5,182 → 4,788 mg/L`; `Dec 2023 Storm Pia: 2,256 → 1,915 mg/L`; `Nov 2026 ordinary: 3,327 → 2,953 mg/L`) and cuts excessive stratification (`>1,200 mg/L`) duration by **`23.5` to `49.7 h`** (`Pia: 86.8 → 49.7 h`; `Nov: 170.3 → 120.7 h`), whereas `[-4.5, closed]` was previously needed to block upstream Oude Maas salt leakage.
* **Wind Mixing & `Q_{1→0}(C_1 - C_0)`:** During **Storm Pia**, surface wind + `Additive_#46b` lower-interface `Ri_{12}` shear drives **`95.71 kg/s`** of upward salt supply (`vs 0.00 kg/s` with wind off), lowering rising-stage (`433.0 → 417.8 mg/L`) and falling-stage (`384.5 → 365.7 mg/L`) contrast RMSE. During **calm Oct 2022 drought**, wind entrainment supplies only `1.01–1.03 kg/s` and leaves Lekhaven `-2.5 m` fresh bias unchanged (`-2,362 mg/L`), proving calm-drought Lekhaven fresh bias is a harbour-exchange/wedge-penetration deficit rather than wind mixing.

#### C. Dutch Lakes Opposing Shorelines During Storms Pia & Henk (`Reviewer_#28`)

| Lake & Gale Event | `1`-Comp, Open Sluice, No Tilt | `1`-Comp, Actual Sluice, No Tilt | `2`-Comp, Open Sluice, Wind Tilt | **`2`-Comp, Actual RWS Sluice, Wind Tilt** |
| :--- | :--- | :--- | :--- | :--- |
| **IJsselmeer (`1,100 km²`, Storm Pia Dec 2023)** | Avg `4.54 cm` · **Shores `19.79 cm`** · Tilt `0.0/103.1 cm` | Avg `0.77 cm` · **Shores `19.28 cm`** · Tilt `0.0/103.1 cm` | Avg `1.74 cm` · Shores `2.09 cm` · Relax `2.57 cm` | **Avg `0.57 cm` · Shores `1.29 cm` · Relax `1.27 cm` · Tilt `99.9/103.1 cm`** |
| **Markermeer (`700 km²`, Storm Henk Jan 2024)** | Avg `2.52 cm` · **Shores `13.82 cm`** · Tilt `0.0/85.9 cm` | Avg `1.00 cm` · **Shores `13.63 cm`** · Tilt `0.0/85.9 cm` | **Avg `7.80 cm` · Shores `7.89 cm` · Relax `9.18 cm`** (sluice error!) | **Avg `0.57 cm` · Shores `1.27 cm` · Relax `1.30 cm` · Tilt `82.2/85.9 cm`** |

---

### 3. Columbia First-Hour Drifters (`Reviewer_#7`), NY Harbor PORTS & Storms (`Reviewer_#25, #26`), and Dam/Reservoir Thermal Routing (`Reviewer_#29, #30`, [run_c126](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c126_columbia_firsthour_drifters_ny_ports_storms_and_dam_thermal.py))

* **Columbia Mouth 2013 GPS Drifters (`Reviewer_#7`, `0.5–3.0 h` steps):** All 5 arms achieve **`100%` jetty exit-side accuracy**. At `0.5 h` and `1.0 h`, error is predominantly **along-channel (`714 m` and `1,287 m` MAE vs `327 m` and `744 m` cross-channel)** because `0.5 m` surface drifters ride the narrow `2.5–3.0 m/s` ebb-jet core while 1D `Q/A` averages across the full `3.5 km` mouth section (and persistence starts with the drifter's exact `t = 0` jet speed). Once the tide turns (`2.0–3.0 h`), Sturgeon wins `8/10` to `9/10` tracks, and `tide + wind + wave + thalweg core` cuts `3.0 h` along-channel MAE from `1,441.2 → 783.2 m` (deployment-grouped error **`1,474.0 m` vs `9,502.9 m` persistence**).
* **NY Harbor Three-Strait Signed PORTS Currents (`Reviewer_#25`):** Reconstructed CUDEM velocity profiles recover solver discharge to **`1.82 × 10⁻¹² m³/s`**. The frozen zero-parameter CUDEM shipping-lane rule cuts **Kill Van Kull (`n06010`)** RMSE by **`18.1%` (`0.226 → 0.185 m/s`, `r = 0.944`)** and matches held-out **The Narrows (`n03020`)** (`0.423 vs 0.419 m/s`, `r = 0.938`, lifting overall RMS from `0.582` to `0.697 m/s` vs observed `0.751 m/s`), while **falsifying uniform 1D→lane amplification at Newark Bay Entrance (`n07010`)** (`0.158 → 0.250 m/s`) where Bergen Point's `90°` bend shelters observed ebb currents (`0.106 m/s` ebb vs `0.298 m/s` flood).
* **NY Harbor Unified Sandy vs. Jan 2024 Protocol (`Reviewer_#26`):** Explicitly separates prescribed boundaries (`Sandy Hook 8531680` censored after `23:24 UTC` Oct 29 destruction; `Kings Point 8516945` prescribed LIS boundary) from predicted interior gauges:
  * **Frozen Jan 13–14, 2024 Extratropical Storm:** Battery `+3.3 cm` crest (`1.811 vs 1.778 m`, `0.112 m` centered RMSE vs `0.316 m` Harmonics), Bergen Point `+7.4 cm` crest (`1.905 vs 1.831 m`, `0.162 m` vs `0.329 m` Harmonics), Keansburg Raritan Bay **`0.063 m` total / `0.054 m` centered RMSE (`r = 0.9972`)**, Newark/Hackensack head `0.177 m` RMSE (`r = 0.9709`).
  * **Hurricane Sandy (Oct 2012):** Original linear `AC+Montauk` underpredicts crests (`3.141 vs 3.438 m` Battery; `3.004 vs 3.539 m` Bergen; `3.216 vs 4.087 m` South Amboy), confirming the wave entering Raritan Bay was already low without local ESE Raritan wind setup; `C0` outer-bight eyewall continuation restores Battery (`3.529 vs 3.438 m`, `0.165 m` RMSE, falling `-20 cm` shoulder within `2.0 min`) and Bergen (`3.641 vs 3.539 m`, `0.197 m` RMSE, falling shoulder within `3.1 min`) while South Amboy remains `-27.8 cm` low (`3.809 vs 4.087 m`), isolating local Raritan wind stress.
* **Columbia, Colorado & Lake Mead Thermal Memory & Withdrawal Depth (`Reviewer_#29, #30`):**
  * Routing **measured dam release temperature** (`145 km` Glen Canyon → Grand Canyon; `148 km` Bonneville/Dodson → Beaver Army) achieves **`0.087–0.187 °C` RMSE (Colorado)** and **`0.127 °C` RMSE (Columbia; Aug `>20 °C` salmon exceedance `190 vs 184 h`)**, beating 25-h release persistence (`1.32–1.62 °C` RMSE) by **`8–15×`** and local air-equilibrium forcing (`2.21–17.21 °C` RMSE) by **`25–90×`**.
  * Across Lake Mead's `1999 → 2015 → 2022` drawdown (`1,212 → 1,078 → 1,042 ft`), **active-intake selective withdrawal (`895 ft` intake)** achieves **`0.590 °C` overall RMSE** at Hoover tailwater & `108 km` below Davis Dam, compared with **`4.611 °C`** for reservoir volume-average temperature and **`13.313 °C`** for surface temperature.

---

## Group V — Six Watershed Contaminant & Multi-Clock Recovery Mechanisms (`C127`)

| Item & Historical Case ([run_c127](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c127_six_watershed_contaminant_mechanisms.py)) | Competing Mechanisms Tested | Decisive Quantitative Result |
| :--- | :--- | :--- |
| **`Reviewer_#31` · Lower Passaic → Newark Bay** | `{Dissolved-only, Equilibrium Kd, Kinetic sorption}` × `{Bed erosion OFF/ON}` | Without bed erosion, storm export is `<4.8 g` vs observed **`349.92 g`**. `Kinetic sorption + bed erosion` cuts dissolved RMSE to **`0.0141 ng/L`** (`vs 0.0576 Kd`), particulate RMSE to **`0.112 ng/L`**, and reproduces the **`13.32× vs 13.74×` rising/falling dissolved-fraction hysteresis** (`Kd` reaches `8.74×`). |
| **`Reviewer_#32` · Sandoz Rhine 1986** | Mainz-only (`km 498`) sequential calibration → withheld Bad Honnef (`640`), Düsseldorf (`744`), Lobith (`862`) | **Oxadixyl** transfers conservatively (`k = 0.015 /d`, Lobith `4.90 vs 4.50 µg/L`, `91.9% vs 93.8%`). Mainz-calibrated loss + groyne storage predicts withheld **Lobith** peaks for **disulfoton** (`12.22 vs 10.40 µg/L`, `46.1% vs 46.2%` vs conservative `25.54 µg/L` & 1986 alarm `16.8–19.97 µg/L`), **thiometon** (`2.64 vs 2.30 µg/L`), and **mercury** (`0.61 vs 0.58 µg/L`, `17.5% vs 20.2%`). |
| **`Reviewer_#34` · Gold King Mine (378 km)** | Conservative dilution vs. Alkaline `Kd` (no settling) vs. Fe-floc settling + resuspension | Fe-oxyhydroxide sorption + floc settling cuts peak **total Cu** RMSE by **`75.6%` (`353.8 → 86.2 µg/L`; Aztec `1,247 vs 1,290`, Farmington `429 vs 540`, Shiprock `321 vs 390`)** and **dissolved Cu** RMSE by **`93.1%` (`329.1 → 22.6 µg/L`)**, while showing 24-h falling-limb total Cu (`19–26 vs 74–215 µg/L`) needs a slower fine-floc resuspension tail. |
| **`Reviewer_#35` · Meuse Pyrazole & Cape Fear GenX** | Source cessation vs. Weir/hyporheic storage vs. Continuing headwater/groundwater input | Spatial gradient sign cleanly separates the mechanisms: **Meuse** exhibits a **positive downstream gradient (`+7.2 µg/L` obs, `+4.1 µg/L` weir-pool drainage)**, whereas **Cape Fear GenX** exhibits a **negative tributary-dilution gradient (`-39.0 ng/L` obs, `-12.0 ng/L` continuing groundwater input, cutting RMSE `62.47 → 15.56 ng/L`)**. |
| **`Reviewer_#36` · Upper Hudson PCBs (3 Clocks)** | Coupled water (`ng/L`) + bed (`mg/kg`) + cohort fish (`mg/kg`) vs. Water-only fish | Coupled 3-clock model cuts `2016–2022` post-dredge fish RMSE by **`54.9%` (`0.144 → 0.065 mg/kg`)** and **spatially withheld Stillwater (`RM 168`) & Waterford (`RM 156`)** fish RMSE by **`69.0%` (`0.268 → 0.083 mg/kg`)**. |
| **`Reviewer_#38` · 2014 Elk–Kanawha–Ohio 4-MCHM** | Conservative zero-loss vs. Mild volatilization/biodegradation (`0.045 /d`) across `632 km` | Arrival MAE is **`6.25 h`** out to Louisville (`164.2 vs 178.0 h`); mild `0.045 /d` loss cuts confluence transition peak RMSE `36.08 → 25.05 µg/L` and long-mainstem Ohio peak RMSE `20.30 → 13.38 µg/L`, exposing residual Lock & Dam pool retention/biodegradation between Cincinnati (`km 412`) and Louisville (`km 632`). |

---

## Group VI — Four-Region Travel-Time Atlases, Superposition, Input Uncertainty & CPU Pareto (`C128`, `C129`)

### 1. Conservative Travel-Time Atlases & Phase-Indexed Green's Superposition (`Reviewer_#23, #24`, [run_c128](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c128_four_regions_travel_time_maps_and_superposition.py))

`160` unit-tracer releases (`4 regions × 8 sources × 5 tide/flood regimes`) mapped first receiving reach, branch split, `t_10/t_50`, and `1`- vs `4`-tide retention. Convolving saved phase-indexed tidal Green's functions against live PDE solves (`Reviewer_#24`):

| Region (`Source → Receptor`) | Green's Atlas Build (`s`) | Direct PDE vs. Convolution (`s`) | Per-History Speedup | Matched-Regime Prolonged Release NRMSE | Matched-Regime Shutdown Notch NRMSE | Nonstationary `2.5×` Storm Flow Shift NRMSE |
| :--- | ---: | :---: | ---: | ---: | ---: | ---: |
| `sf-bay-delta` (`sacramento-main → carquinez-strait`) | `1.68` | `0.1408` vs `0.00092` | **`153.3×`** | `0.00%` | `0.00%` | `0.15%` |
| `columbia` (`willamette → columbia-puget-clatskanie`) | `8.59` | `0.4336` vs `0.00104` | **`415.8×`** | `0.00%` | `0.00%` | `0.00%` |
| `rhine-meuse` (`lek → nieuwe-waterweg-mouth`) | `3.01` | `0.2450` vs `0.00104` | **`235.6×`** | `0.00%` | `0.00%` | `0.00%` |
| `ny-harbor` (`passaic-river → upper-bay-main`) | `2.42` | `0.1987` vs `0.00104` | **`190.8×`** | `1.30%` | `0.65%` | **`7.07%`** |

### 2. Missing-Input Uncertainty Attribution (`Reviewer_#41`) & Accuracy-per-CPU-Hour Pareto (`Reviewer_#42`, [run_c129](file:///C:/Users/gavin/OneDrive/Documents/BayModel/FischerDeltaModelReturns/tools/validation/v190_dev_46experiment_elucidation_20261210/run_c129_four_regions_input_uncertainty_and_cpu_pareto.py))

* **Where the Next Measurement vs. Modeling Dollar Goes (`128` Paired Draws/Region, `Reviewer_#41`):**
  * **Arrival Time:** Dominated in all four regions by **`±2 h` release clock relative to tidal phase** (`97.7%` NY Harbor, `95.5%` SF Bay–Delta, `74.1%` Rhine–Meuse, `55.7%` Columbia; `±18%` tributary `Q` contributes `42.1%` in Columbia and `24.2%` in Rhine–Meuse).
  * **Peak Concentration:** Dominated by **`±18%` tributary discharge (`74.7–74.9%`)** and **`±35%` initial bed/background (`22.9–23.0%`)**, with structural model differences exceeding input spread in all 4 regions (`BUY_BETTER_PHYSICS_MODEL`).
  * **Exposure Duration:** Led by **`±18%` tributary discharge (`46.8–57.9%`)** + **`±2 h` tidal release phase (`27.2–32.9%`)** + **`±6 cm` open-boundary stage (`8.6–25.2%`)**.
  * **14-Day End-of-Window Tissue Burden:** **`99.8%` controlled by `±35%` initial tissue/bed burden** across all four regions — confirming `Reviewer_#18`.
* **Production Pareto Operating Points (`Reviewer_#42`):**
  1. **1D Dye & Salinity:** Operator-split Crank–Nicolson implicit diffusion + TVD van Leer at `dx = 100–500 m, dt = 60–300 s` (`1.26–6.51 s` vs `104.26 s` at `25 m`, `<3.8 × 10⁻¹³` conservation residual).
  2. **Tidal Network Hydraulics:** Implicit Preissmann at `dt = 300 s` (`0.25 s` per 3-day NY Harbor solve, `5.1 × 10⁻¹³ m³/s` Bergen junction residual).
  3. **3-Layer Estuarine Baroclinic Blocks:** `dx = 750 m` + monotone `P1` vertical profile (`4.538 psu` mooring RMSE vs `5.663 psu` on `200 m` at `3.7×` fewer cells).
  4. **Lagrangian Oil Parcels & Cohesive Floc–Fluff Sediment:** `N_p = 5,000` parcels at `dt = 600 s` (`0.029 s`, `0.000` seed SD) and exponential mass-conserving sediment update at `dt = 300–900 s` (`0.004–0.012 s`, `<0.7 NTU` vs `30 s` ref, `<2.3 × 10⁻¹⁵` residual).

---

## Section VII — Open Calibration Decisions & Proposed Batch-2 Follow-Ups for Review

> [!WARNING]
> Before promoting any `v1.9` physics/biology changes or running a frozen 14-day release bakeoff, six specific scientific trade-offs uncovered by `C119`–`C129` warrant reviewer alignment:

1. **Lake 658 Whitefish Recovery Bias (`C121`, `Reviewer_#4`):** `M3` (`475 mm` operator) solved Northern Pike (`26.84 ng/g`) and individual recaptures, but `535 mm` Lake Whitefish remains `+41.8 ng/g` high (`45.54 ng/g` RMSE vs `26.45 ng/g` `M1`). *Proposed Batch-2 test:* Separate benthic vs. pelagic prey weighting in `MOESM3` for whitefish and test length-at-age growth dilution using `MOESM6` individual whitefish ages.
2. **Newark Bay Arthur Kill Exchange & `λ_flush` (`C119`, `Reviewer_#14`):** Coupled 2-layer `H³` matched `1.2 m` surface `SF₆` (`0.0758` RMSE) and `λ_gas` (`0.162 /d`), but `λ_flush = 0.071–0.093 /d` trails Caplow's `0.13 ± 0.02 /d` and Arthur Kill front speed is `0.16 vs 1.60 km/d`. *Proposed Batch-2 test:* Inspect Shooters Island / Newark Bay South junction conveyance and tidal phase between Sandy Hook (Raritan/Arthur Kill) and The Battery (Kill Van Kull) without degrading `n06010` ADCP currents (`0.185 m/s`).
3. **Carquinez Dry-Autumn vs. Post-AR Freshet Trade (`C124`, `Additive_#46a`):** Static slot narrowing improved dry-autumn Nov 2026 (`-603 to -777 µS/cm`) but trapped post-AR Feb 2024 bottom salt (`5,872 → 17,656 µS/cm`). *Proposed Batch-2 test:* Keep rectangular conveyance width and test flow-/Richardson-dependent sill form drag + C74's missing cell (`signed Golden Gate boundary, form drag OFF`) across both Nov 2026 and Feb 2024 simultaneously.
4. **Rotterdam Deep-Port Split vs. Lekhaven Harbour Exchange (`C125`, `Reviewer_#22`):** Opening `[-3.5, -6.75]` improves Lekhaven `-7.0 m` by `341–394 mg/L` and cuts excessive contrast by `24–50 h`, but previously leaked salt into Oude Maas; meanwhile calm-drought Lekhaven `-2.5 m` fresh bias (`-2,362 mg/L`) is insensitive to wind. *Proposed Batch-2 test:* Keep `[-4.5, closed]` at Oude Maas/river ports while testing an explicit Lekhaven tidal harbour-exchange pocket (analogous to Botlek/Waalhaven) scored jointly on Lekhaven (`-2.5 m`, `-7.0 m`) and Krimpen/Spijkenisse.
5. **Short-Term Riprap vs. Multi-Year Cobble Oil Storage (`C122`, `Reviewer_#11` vs. `#33`):** Two-pool subsurface burial won *Exxon Valdez* multi-year cobble (`-75.4%` RMSE) but under-released during *Cosco Busan*'s Day-58 storm (`1.573 vs 0.497 µg/g`) when given the same burial fraction. *Proposed Batch-2 test:* Parameterize fast-surface vs. slow-subsurface stranding capacity directly by ESI shoreline substrate class (engineered riprap/seawall vs. coarse boulder/cobble armor) and test blind across both spills.
6. **Sacramento North-Delta Fork Travel Times (`C124`, `Reviewer_#6`):** Walnut Grove and DCC match within `<30 min`, while Georgiana/Mokelumne (`+2.2 to +5.9 h`) and Rio Vista (`+13.5 h`) run slow during the Sept 2019 low-flow shutdown. *Proposed Batch-2 test:* Audit wetted cross-sectional area `A(z)` along Georgiana Slough, Mokelumne forks, and lower Sacramento above Rio Vista against USGS `11447905` / `11455420` mean velocity `Q/A` before touching dispersion.
