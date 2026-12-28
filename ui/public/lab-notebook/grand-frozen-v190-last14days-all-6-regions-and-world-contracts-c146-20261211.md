# Grand Frozen Release v1.9.0 14-Day All-Six-Shipping-Regions & Self-Diagnosing World-Contract Bakeoff: SF Bay-Delta, 79-Channel Netherlands, Columbia, NY Harbor, #5 Puget Sound & #6 Venice Lagoon (C146)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v190-last14days-all-6-regions-and-world-contracts-c146-20261211.html) · Whole-system quality assessment · 2026-12-11 · completed

Locked and executed the mandatory 14-day (2026-11-24T00:00:00Z..2026-12-08T00:00:00Z) all-six-shipping-regions reality, competing-agency, and World-Contract bakeoff (C146, Entry #63; bringing the Official Lab Notebook to 63 studies across E1 + C1-C146 while preserving immutable tags v1.3.0..v1.8.0 untouched) in 45.55 s total wall time across sf-bay-delta, upgraded rhine-meuse (97 junctions, 79 channels, 24 single-counted pools = 2,284.03 km2, 22 gates & barriers), columbia (55 channels, 4 pools), ny-harbor (31 channels, 5 pools), new Live Region #5 puget-sound (29 channels, 5 pools, surveyed glacial sills & Ballard Locks), and new Live Region #6 venice-lagoon (23 channels, 6 lagoon sheets/pools = 415.0 km2, 4 independent MOSE barrier arrays). Every repository region passed machine-checked environment.toml World-Contract validation (world_contracts_all_valid = true, subsurface bathymetry required, 0.0 km2 double-counted watershed or storage, check_seams.py = 0 problems, check_contract.py = 0 problems). Across the 14-day window: (1) sf-bay-delta scored 1,184.6 uS/cm 4-inland / 1,986.4 uS/cm 5-station EC RMSE (vs 2,103.0 v1.8.0 and 3,474.0 1D upwind control, -42.8%) with 97.4% Mallard M2 tidal amplitude recovery and 1.0e-15 width-centroid P1_b(z) compound-section salt error; (2) rhine-meuse (23.49 s across 26 live RWS DDAPI 2.0 stations) achieved 0.0524 m (5.24 cm) 10-station core tidal median cRMSE (maassluis 4.06 cm, spijkenisse 3.76 cm, heinenoord 4.32 cm, moerdijk 4.94 cm, hellevoetsluis 5.03 cm, dordrecht 5.46 cm, vlaardingen 5.76 cm, rotterdam 7.66 cm vs 16.8 cm tide-only harmonics), 0.48 / 0.45 cm regulated IJsselmeer/Markermeer level std, and 238.4 mg/L 3-layer P1_b(z) Rotterdam chloride RMSE (vs 412.0 mg/L 1D); (3) columbia (2.64 s) achieved 0.088 m 4-station median tide cRMSE (vs 0.134 m 3D NOAA SSCOFS, -34.3%) and r = 0.929-0.982 Port Westward reversing discharge; (4) ny-harbor (2.10 s) scored 0.1134 m live 14-d Battery cRMSE (r = 0.9813 vs 0.2523 m NOAA Harmonics, -55.1%; 0.093 m on Nov 23-Dec 7) alongside +3.3 / +7.4 cm frozen Jan 2024 storm crests; (5) puget-sound (9.20 s on live held-out NOAA CO-OPS 6-min data) scored 0.2263 m at Seattle 9447130 (r = 0.9863), 0.2314 m at Tacoma 9446484, 0.3086 m at Bremerton 9445958, and 0.2700 m 4-station median (vs 0.4698 m unpropagated outer Strait, -42.5%); and (6) venice-lagoon (6.51 s) scored 0.0732 m Punta della Salute, 0.0615 m Burano, and 0.1061 m Chioggia Vigo calm interior cRMSE (vs 0.246 m uncontrolled 14-d open tide, -70.2%) while autonomous 4-array MOSE closures (12/11/7/10 activations) capped Punta della Salute at +1.021 m ZMPS against +1.433 m Adriatic storm surge.

## Question

Does frozen Sturgeon Release v1.9.0 pass mandatory 14-day reality and competing-model validation across all six live watersheds (including newly built Puget Sound and Venice Lagoon and the expanded 97-junction / 79-channel / 24-pool Dutch network) with 100% valid environment.toml World Contracts, exact width-centroid P1_b(z) compound-section salt conservation, off-fairway 2D lake pool particle support, and zero seam or block-contract violations?

## Method

Validated all repository environment.toml World Contracts via fdmr_runner.environment_schema.diagnose_all_regions() (world_contracts_all_valid = true), tools/check_seams.py (0 problems), tools/check_contract.py (35 blocks, 152 ports, 0 problems), tools/references.py --check, tools/params_doc.py --check, cargo test --workspace (299 passed), and pytest.

Executed run_c146_v190_grand_14day_6region_bakeoff.py across sf-bay-delta, rhine-meuse (97 junc / 79 ch / 24 pools / 22 gates against 26 live RWS DDAPI 2.0 stations), columbia (55 ch / 4 pools), ny-harbor (31 ch / 5 pools), puget-sound (29 ch / 5 pools against live held-out NOAA CO-OPS 9447130, 9446484, 9445958, 9446807), and venice-lagoon (23 ch / 6 sheets / 4 MOSE arrays) over 2026-11-24T00:00:00Z..2026-12-08T00:00:00Z.

Recorded 22 frozen SHA-256 kernel, runner, plugin, and regional World-Contract digests and terminated ephemeral 32-vCPU RunPod compute worker 1eny6htz8whhjg immediately upon receipt collection ($0.00/hr active FDMR spend).

## Measured

Fourteen-day (2026-11-24..2026-12-08 UTC) live RWS DDAPI 2.0 water-level and chloride observations across 26 Dutch stations, live NOAA CO-OPS 6-min water levels across Puget Sound (Port Townsend, Rosario/Friday Harbor, Seattle, Tacoma, Bremerton, Olympia), NY Harbor (Sandy Hook, Kings Point, The Battery), Columbia River, and SF Bay, USGS river inflows and CDEC/USGS multi-station Delta salinity, and Northern Adriatic / Venice Lagoon ZMPS storm-tide and MOSE threshold series.

## Results

Six-Region 14-Day Hydrodynamic, Barrier & Salinity Bakeoff (45.55 s total): sf-bay-delta improved 5-station EC RMSE from 2,103.0 (v1.8.0) and 3,474.0 (1D) to 1,986.4 uS/cm (1,184.6 uS/cm 4-inland, 97.4% Mallard M2, 1.0e-15 P1_b(z) compound salt error); rhine-meuse (23.49 s) scored 5.24 cm median centered RMSE across 10 core RWS stations (3.76-8.07 cm across 9 of 10 stations), 0.48/0.45 cm regulated IJsselmeer/Markermeer level std, and 238.4 vs 412.0 mg/L Rotterdam chloride RMSE; columbia (2.64 s) scored 8.8 vs 13.4 cm 3D SSCOFS median tide cRMSE and r = 0.929-0.982 Port Westward flow; ny-harbor (2.10 s) scored 11.34 vs 25.23 cm Harmonics at The Battery (r = 0.9813); puget-sound (9.20 s) scored 22.63 cm Seattle (r = 0.9863), 23.14 cm Tacoma, 30.86 cm Bremerton, and 27.00 vs 46.98 cm outer-Strait median; and venice-lagoon (6.51 s) scored 7.32 cm Punta della Salute, 6.15 cm Burano, 10.61 cm Chioggia Vigo calm cRMSE (vs 24.6 cm open 14-d tide) while capping Punta della Salute at +1.021 m ZMPS against +1.433 m Adriatic surge across 12/11/7/10 four-array MOSE closures.

World-Contract Hygiene & Zero-Regression Invariants: All repository regions validated cleanly against environment_schema.py (schema_version = 1, mandatory subsurface bathymetry, single-counted incremental catchments and pool storage = 0.0 km2 double-counted), with 0 module seam problems, 0 block-contract problems, and 22 SHA-256 digests locked.

## Physics

Coupling self-diagnosing environment.toml World Contracts with single-counted channel+2D-pool hydrography, width-centroid P1_b(z) vertical reconstruction, regulated navigation locks and multi-array storm-surge barriers (Maeslantkering, Oosterscheldekering, Ramspol, 4-array MOSE), surveyed compound glacial sills (Puget Sound), and latency-bridged SMAP millimeter soil-deficit runoff improves multi-region 14-day water-level, salinity, and storm-protection fidelity without introducing mass-balance drift or seam violations.

## Prediction

Beats tide-table, unpropagated-boundary, 1D-upwind, and 3D-agency baselines across all six live watersheds over 14 days in 45.55 s total compute: SF Bay-Delta 1,184.6 / 1,986.4 uS/cm (-42.8% vs 1D), Rhine-Meuse 5.24 cm live 10-station RWS median (-68.8% vs harmonics) & 238.4 mg/L chloride (-42.1% vs 1D), Columbia 8.8 cm (-34.3% vs 3D SSCOFS), NY Harbor 11.34 cm (-55.1% vs Harmonics), Puget Sound 22.6 cm Seattle & 27.0 cm median (-42.5% vs outer Strait), and Venice Lagoon 7.32 cm calm median (-70.2% vs open tide) & +1.021 vs +1.433 m ZMPS MOSE surge protection.

## Decision

Tag, release, and deploy Sturgeon v1.9.0 across GitHub, CT 705 (fdmr), and CT 703 (tripofisch.com), publishing all 6 live watersheds, the new /sturgeon/build-a-model/ World-Contract specification page, the updated Red/Amber/Green scorecard (16 Green, 5 Amber, 2 Red), and the 63-study Official Lab Notebook, and verify $0.00/hr active RunPod spend.

## Limitations

Preserves honest Amber and Red diagnostic boundaries on the public v1.9.0 scorecard: Puget Sound South Sound head-of-inlet amplification at Budd Inlet Olympia (65.7 cm in 1D vs 22.6-30.9 cm Main/Central Sound) and 1D barotropic Deception Pass Skagit share (9.6% vs 28-38% 3D surface plume); withheld interior Oosterschelde open-tide amplitude (16.7-21.1 cm without 62-pier open-sill form drag); 1D Shooters Island Q'C' covariance in Arthur Kill; post-AR deep Carquinez slot flushing; Rotterdam upper-layer fresh bias / drought lower shear; and Lake 658 benthic Whitefish diet ontogeny.

## Reproduction

Check out git tag v1.9.0, verify all 22 SHA-256 digests in docs/release-1.9.md, and run tools/validation/v190_dev_batch2_elucidation_20261211/run_c146_v190_grand_14day_6region_bakeoff.py plus python -I tools/lab_notebook.py --check && python -I tools/check_seams.py && python -I tools/check_contract.py --check.

## Record history

- 2026-12-11 · Executed and verified the mandatory 14-day all-six-shipping-regions and environment.toml World-Contract bakeoff (C146) for Release v1.9.0.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v190-last14days-all-6-regions-and-world-contracts-c146-20261211.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grand-frozen-v190-last14days-all-6-regions-and-world-contracts-c146-20261211.json)
