# Above-sill face-aperture kernel repair in layered.rs, paired 200 m Anderson-vs-Picard parity, Reynolds sill-flux decomposition & Bosphorus cross-geography validation (C70-C75)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sill-aperture-kernel-repair-200m-parity-and-bosphorus-c70-c75-20261209.html) · Coupling and restart · 2026-12-09 · completed

Closed the two highest-priority physical and numerical questions from C68-C69 across six diagnostics and kernel experiments (C70-C75). First, the paired 14-day dx = 200 m Rotterdam audit proved that LayeredScratch plus Safeguarded Anderson AA(m=4) cut fine-grid CPU time from 2,596.0 s to 1,325.5 s (1.958x combined; 1.296x Anderson over v4 Picard) while matching Picard's hourly chloride trajectory across all 336 hours to 0.000 mg/L RMSE at Lekhaven (-2.5, -5.0, -7.0 m; 0.002 mg/L max abs) and 0.160-0.171 mg/L at Spijkenisse, permanently closing the C18 convergence gap. Second, multi-cell salt budgets (C71-C73) and exact Reynolds flux decomposition at San Pablo-Carquinez face 19 (overline{Q_2 C_2} = overline{Q_2} overline{C_2} + overline{Q_2' C_2'} = 10,953.7 + 4,346.6 = 15,300.3 kg/s = 6.61M t over Days 10-14) isolated a fundamental discretization jump in crates/fdmr-math/src/layered.rs: across a bed step z_sill = max(bed_L, bed_R), momentum tested 1 cm overlap (hi - lo >= H_MIN) to open a face, but once open multiplied u by the full deep-pocket area (including 13.5 m of water blocked behind the sill wall) and evaluated pressure midpoint zm inside solid rock. Implementing Block::layer_aperture_above (v5) eliminated the 1,225x sill-opening discharge jump in a 2-cell bed-step sweep (18.373 -> 0.015 m3/s at 1.1 cm overlap while keeping flat-bed columns bit-identical), slashed Feb 2024 Days 10-14 Carquinez bottom import on unmodified -27.5 m bathymetry by 99.986% (6.61M t -> 993.5 t, cutting lower 19 ft storm RMSE by 40.2%, 11,376 -> 6,797.5 uS/cm), beat 1D on all 4 climates including Jun 2023 snowmelt (-51.6%, 5,059.5 -> 2,450.7 uS/cm), cut Oct 2022 Rotterdam drought Lekhaven stratification RMSE by -150 mg/L (884 -> 734 mg/L), and doubled Istanbul's Bosphorus Mediterranean lower undercurrent (1,229.9 -> 2,436.3 m3/s) with zero site-specific tuning.

## Question

Does Safeguarded Anderson AA(m=4) converge to the exact same hourly vertical chloride trajectory as Picard on the fine dx = 200 m Rotterdam mesh, what physical or numerical mechanism caused the sudden Feb 12-14 bottom-salt surge across the San Pablo-Carquinez sill, and does repairing above-sill face aperture in layered.rs improve Carquinez, Rotterdam, and Istanbul's Bosphorus simultaneously without bathymetry tuning?

## Method

Ran paired 14-day dx = 200 m Rotterdam simulations comparing v4 Picard and v4 Safeguarded Anderson on identical LayeredScratch physics across all 336 evaluation hours, plus C70/C72 isolating spun-up harbours (1,181 -> 1,084 mg/L in Oct 2022 drought) and inland river-port partitions [-3.5, closed], [-4.5, closed], and [-6.0, closed] with raw accepted-substep (V_in, V_out, V_net) layer ledgers.

Instrumented a 5-cell Carquinez control volume (faces 19..24) across Feb 2024 flood limbs (C71-C73), computed accepted-substep Reynolds decomposition overline{Q_2 C_2} = overline{Q_2} overline{C_2} + overline{Q_2' C_2'} at face 19, tested a 2x2 Pinole trench geometry x form-drag matrix, executed a controlled 2-cell bed-step sweep (-27.5 m -> -14.0 m sill) comparing v4 vs Block::layer_aperture_above (v5), and evaluated v5 across 4 Bay-Delta climates (including Jun 2023 snowmelt lunar spring/neap), Rotterdam, and Istanbul's two-sill Bosphorus Strait (C74-C75).

## Measured

336 paired hourly 200 m multi-depth Rotterdam chloride trajectories; accepted-substep volume and salt ledgers across Carquinez faces 19..24 and Rotterdam inland/mouth ports; 4 Bay-Delta 14-day windows (Nov 2026, Sep 2022 drought, Feb 2024 flood, Jun 2023 snowmelt) at dual-elevation USGS 11455780 Benicia + 4 CDEC 15-min inland stations; and two-sill Bosphorus exchange discharges and halocline profiles.

## Results

200 m Anderson-Picard trajectory identity & Rotterdam port attribution (C70, C72, C73): LayeredScratch cut 200 m runtime 1.511x (2,596.0 -> 1,718.4 s Picard) and Anderson cut it a further 1.296x to 1,325.5 s (1.958x total) with hourly trajectory RMSE of 0.000 mg/L at Lekhaven (-2.5, -5.0, -7.0 m) and 0.160-0.171 mg/L at Spijkenisse. In Oct 2022 drought, spun-up harbours isolated under the signed mouth cut median RMSE by -97 mg/L (1,181 -> 1,084 mg/L) and raised all-hours Lekhaven contrast 4.0 -> 77.2 mg/L; [-3.5, closed] proved closing bottom river injection (removing arm8's 2,150.2 Mm3 L2 inflow / 2,097.9 Mm3 L2 outflow two-way dilution) accounts for 87.5% (Nov, 467.0 mg/L) and 65.3% (Oct, 986.0 mg/L) of [-4.5, closed]'s regional gain (445.5 / 934.0 mg/L).

Carquinez salt budget, Reynolds decomposition & 2-cell sill-step proof (C71-C74): Days 10-14 Benicia salt excess came entirely from +6,609,743 t landward L2 import across face 19 (71.6% mean countercurrent 10,953.7 kg/s + 28.4% tidal pumping 4,346.6 kg/s), whereas narrowing Pinole trench starved drought salt supply (-21,788 uS/cm upper bias) while leaving lower flood concentration high (15,081-18,613 uS/cm). In the 2-cell (-27.5 -> -14.0 m) sill sweep, v4 jumped from 0.000 to 18.373 m3/s (3,063.6 kg salt in 5 s) at 1.1 cm overlap, whereas v5's layer_aperture_above opened at 0.015 m3/s (1,225x smaller) and grew smoothly (0.027, 0.068, 0.137, 0.347, 0.708 m3/s).

Cross-region & 4th-climate gains from layer_aperture_above (C74-C75): On unmodified -27.5 m Carquinez bathymetry, v5 beat 1D across all 3 earlier windows (3,062.9 vs 3,280.1; 2,761.2 vs 4,121.8; 2,061.2 vs 2,131.5 uS/cm); with signed Golden Gate mouth + form drag, Days 10-14 face 19 import fell 99.986% (6.61M t -> 993.5 t), eliminating the Feb 12-14 42,697 uS/cm spike and cutting lower 19 ft storm RMSE by 40.2% (11,376 -> 6,797.5 uS/cm), while cutting Jun 2023 snowmelt 5-station RMSE by 51.6% (5,059.5 -> 2,450.7 uS/cm; 4-inland 567.3 uS/cm). On Rotterdam Oct 2022 drought, v5 cut Lekhaven stratification RMSE from 884 to 734 mg/L (-150 mg/L), and on Istanbul's Bosphorus (-32.5/-96/-60 m) v5 doubled Mediterranean lower undercurrent (1,229.9 -> 2,436.3 m3/s) and restored sill stratification ([17.60, 33.59, 38.50] psu).

## Physics

Hydrostatic pressure-evaluation elevation and active cross-sectional discharge aperture across discontinuous bed steps (z_sill = max(z_bed,L, z_bed,R), Krvavica et al. 2017), accepted-substep Reynolds decomposition of baroclinic countercurrent vs tidal-pumping salt flux, inland river-port vertical inflow partitioning, and fine-mesh fixed-point convergence of safeguarded Type-II Vector Anderson acceleration.

## Prediction

At dx = 200 m, Anderson and Picard trajectories agree to 0.000-0.171 mg/L RMSE across all 7 station-depths; clipping momentum and discharge face aperture strictly to water at or above z_sill eliminates the 1,225x threshold jump (18.373 -> 0.015 m3/s), removes the Feb 12-14 42,697 uS/cm Benicia bottom spike on unmodified bathymetry (-40.2% lower-sensor RMSE), cuts Jun 2023 snowmelt 5-station RMSE by 51.6% (2,450.7 vs 5,059.5 uS/cm), lowers Oct 2022 Rotterdam drought stratification RMSE from 884 to 734 mg/L (regional median 934-945 mg/L vs 1,084 arm8), and doubles the Bosphorus lower Mediterranean undercurrent while restoring sill halocline stratification.

## Decision

Promote Block::layer_aperture_above into crates/fdmr-math/src/layered.rs with regression unit test sill_step_aperture_opens_continuously_without_pocket_area_jump, reject artificial Pinole trench narrowing, adopt Safeguarded Anderson + LayeredScratch for both 200 m and 750 m coupled runs, and retain [-4.5, closed] with spun-up harbours for multi-climate Rotterdam testing.

## Limitations

Ungated form drag across 2.4-6.8 km wide San Pablo and Suisun bay cells still adds extra barotropic resistance outside narrow bedrock throats (resolved in C81 via set_form_drag_max_width).

Low base entrainment (5.5e-6) in C70-C74 limited L1 -> L0 concentration enrichment at Rotterdam regardless of Ri_damping (resolved in C79/C81 by restoring base entrainment/exchange).

## Reproduction

Run cargo test --release -p fdmr-math sill_step_aperture_opens_continuously_without_pocket_area_jump and inspect tools/validation/v140_grand_14day_multiclimate_bakeoff_20261209/evidence/{two_cell_sill_sweep_v4_vs_v5,c70_and_200m_paired,c71_benicia_budget_and_c70_shares,c72_summary,c73_summary,c74_v5_summary,c75_summary}.json.

## Record history

- 2026-12-09 · Completed C70-C75, promoted Block::layer_aperture_above into crates/fdmr-math/src/layered.rs, and verified across Carquinez, Rotterdam, and Bosphorus.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sill-aperture-kernel-repair-200m-parity-and-bosphorus-c70-c75-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sill-aperture-kernel-repair-200m-parity-and-bosphorus-c70-c75-20261209.json)
