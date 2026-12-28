# Sealed Four-Region Extreme & Calm Holdout Vault plus Frozen Release v1.6.0 14-Day All-Four-Shipping-Regions Reality and Incumbent Bakeoff (C97-C98)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210.html) · Whole-system quality assessment · 2026-12-10 · completed

Unsealed and evaluated four untouched multi-region extreme and calm holdout windows once with zero retuning (C97) and executed the frozen Release v1.6.0 14-day reality and incumbent bakeoff across ALL FOUR live shipping regions (sf-bay-delta, columbia, rhine-meuse, and new Region #4 ny-harbor; 2026-11-23T00:00:00Z to 2026-12-07T00:00:00Z, C98, SHA-256-locked across 16 Rust, Python, and regional TOML files; 56 Official Lab Notebook entries covering 102 studies/sub-campaigns E1 + C1-C98 while preserving immutable v1.3.0 at 99634e0f, v1.4.0 at 74ef00c2, and v1.5.0 at e7f9698e). (1) Region #4 New York Harbor (31 braided channels + 4 single-counted pools, 1.95 s wall time): driven strictly by Sandy Hook (8531680) + Kings Point (8516945) + 6 non-nested USGS rivers, v1.6.0 beat NOAA Operational Harmonics at held-out interior The Battery (8518750) by 60.6% on centered tide RMSE (0.0922 vs 0.2340 m) and 63.3% on total water-level RMSE (0.1106 vs 0.3016 m; high-water MAE 0.088 m, timing MAE 14.6 min; Apr 2026 holdout 0.1232 m), while scoring r = 0.9451 (0.288 m/s RMSE across 3,476 ADCP readings) in Kill Van Kull (n06010). (2) Rhine-Meuse 62-Channel + 11-Pool + 10-Gate Network & 3-Layer Rotterdam (7.34 s 1D / 91.9 s 3-layer): adding single-counted IJsselmeer (1,100 km2), Markermeer (700 km2), Zwarte Meer (17 km2 RWS), Ketelmeer (TOP10NL), Afsluitdijk/Houtribdijk/Oranjesluizen/IJmuiden/Katwijk/Den Helder sluices, Balgstuw Ramspol, and Oosterschelde preserved core 10-station tide accuracy within 0.0025 m of v1.5.0 (mean 0.0696 vs 0.0671 m; Maassluis 0.0448 m, Spijkenisse 0.0426 m, Heinenoord 0.0446 m, Storm Ciaran Maassluis 0.0389 m), cut northern lake RMSEs to 0.0444 m at Lelystad (+0.011 m bias), 0.0829 m at Den Oever (0.0421 m centered; Apr 2026 0.0816 m), and 0.152 m at Kampen (+0.133 vs +0.290 m pileup; Apr 2026 0.0946 m), and held 14-day 3-layer Rotterdam chloride at 412.0 mg/L (-26.0% vs 1D SOBEK 556.5, -21.3% vs v1.4.0 523.5) with r = 0.873 on the Aug 2022 WUR ship CTD transect. (3) Columbia 55-Channel + 4-Pool + 2-Culvert Network (7.19 s, zero Columbia-fitted parameters, n = 0.026): adding direct-Warrenton Skipanon, single-counted Baker/Youngs intertidal flats, Coal Creek Slough, Coweeman, Washougal, Johnson Creek, 3-connection Vancouver Lake, and dated-Dairy-Creek Sturgeon Lake cut held-out Port Westward USGS discharge RMSE by a further 14.2% vs v1.5.0 and 89.2% vs v1.4.0 (18,106.3 -> 2,274.0 -> 1,952.0 m3/s, r = 0.9396; Nov 2021 AR holdout 1,490.6 m3/s, r = 0.9134; Apr 2026 holdout 1,202.2 m3/s, r = 0.9523), cut held-out Vancouver discharge RMSE by 6.1% vs v1.5.0 (425.9 -> 399.9 m3/s, r = 0.8924), and slashed Kalama & St Helens high-water timing MAE from 96 & 64 min down to 15.6 & 17.4 min, while adding 73.2 km2 of un-retuned intertidal/lake prism modestly increased centered tide RMSE by 0.2-3.5 cm (0.157, 0.152, 0.146, 0.168 m vs SSCOFS 0.139, 0.152, 0.135, 0.150 m). (4) SF Bay-Delta: preserved 2,249.2 uS/cm 14-day 5-station salinity (-31.4% vs 1D 3,280.1), 0.0362 m Richmond tide (-37.7% vs 3D SFBOFS; Apr 2026 holdout 0.0613 m), 0.3426 m SF Bar waves (-77.5% vs v1.3.0), 14.12 NTU Feb 2024 storm mud (-54.1%), and 3,340.8 vs 7,247.9 uS/cm (-53.9%) Belden's Landing Aug 2018 SMSCG gate operation.

## Question

When all networks, single-counted pools, sluice/culvert operating rules, and physics closures are frozen without retuning, how does Release v1.6.0 perform on the four sealed extreme/calm holdouts and across all four live shipping regions on the 14-day reality and incumbent bakeoff?

## Method

Unsealed and ran C97 once across four disjoint holdout windows: (1) Nov 10-24, 2021 Pacific Northwest Atmospheric River on Columbia (617 m3/s Nehalem, 1,008 m3/s Cowlitz, reopened post-2018 Dairy Creek); (2) Dec 30, 2022 - Jan 19, 2023 California 9-AR siege on Yolo Bypass and separated North/South SF Bay tributaries; (3) Nov 1-15, 2023 Storm Ciaran across the 62-channel + 11-pool + 10-gate Netherlands network; and (4) Apr 10-24, 2026 ordinary non-storm fortnight across all 4 regions.

Ran C98 paired 14-day reality & incumbent bakeoff (2026-11-23T00:00:00Z..2026-12-07T00:00:00Z, 48 h spin-up from Nov 21) across sf-bay-delta, columbia (55 ch, 4 pools, 2 culverts), rhine-meuse (62 ch, 11 pools, 10 gates + 3-layer Rotterdam), and ny-harbor (31 ch, 4 pools), locking SHA-256 hashes across 16 core Rust, Python, and regional TOML files while preserving immutable tags v1.3.0 (99634e0f), v1.4.0 (74ef00c2), and v1.5.0 (e7f9698e).

## Measured

Sealed holdout observations (Nov 2021 NOAA 9439040/9440569/9439201 & USGS 14246900/14144700; Jan 2023 USGS 11453000 & 5 Bay creeks; Nov 2023 Rijkswaterstaat Storm Ciaran gauges; Apr 2026 4-region NOAA/USGS/RWS gauges) plus 14-day Nov 23 - Dec 7, 2026 measurements across SF Bay-Delta, Columbia, Rhine-Meuse, and New York Harbor (NOAA 8518750 The Battery, 8531680 Sandy Hook, 8516945 Kings Point, PORTS ADCP n06010 Kill Van Kull, 6 USGS rivers) alongside NOAA Harmonics, 3D SFBOFS, 3D SSCOFS, DSM2-style 1D, and SOBEK-style 1D.

## Results

Region #4 New York Harbor 14-Day Bakeoff & Holdout (C98, C97): Solved 14 days + 48 h spin-up across 31 braided channels & 4 pools in 1.95 s, beating NOAA Harmonics at held-out The Battery (8518750) by 60.6% centered (0.0922 vs 0.2340 m) and 63.3% total level (0.1106 vs 0.3016 m; high-water MAE 0.088 m, timing MAE 14.6 min; Apr 2026 holdout 0.1232 m) because the dynamic Preissmann solver captures non-astronomical Atlantic/Long Island Sound coastal storm surge and Hudson inflow setup, while tracking 3,476 Kill Van Kull ADCP current observations at r = 0.9451 (0.288 m/s RMSE).

Rhine-Meuse 62-Channel + 11-Pool + 10-Gate & 3-Layer Rotterdam (C98, C97): Preserved core 10-station centered tide RMSE within 0.0025 m of v1.5.0 (mean 0.0696 vs 0.0671 m; median 0.0518/0.0562 m; Maassluis 0.0448 m, Spijkenisse 0.0426 m; Storm Ciaran centered RMSE 0.0389-0.0750 m across Maassluis/Spijkenisse/Vlaardingen/Dordrecht/Rotterdam), achieved 0.0444 m total level RMSE at Lelystad Houtribdijk (+0.011 m bias), 0.0829 m at Den Oever (0.0816 m in Apr 2026), and 0.152 m at Kampen (0.0946 m in Apr 2026), and held 3-layer Rotterdam chloride at 412.0 mg/L (-26.0% vs 1D SOBEK) plus 6.087 psu (r = 0.873) on the Aug 2022 ship CTD transect.

Columbia 55-Channel + 4-Pool + 2-Culvert & SF Bay-Delta (C98, C97): Improved held-out Port Westward USGS tidal discharge RMSE to 1,952.0 m3/s (-14.2% vs v1.5.0 2,274.0, -89.2% vs v1.4.0 18,106.3, r = 0.9396; Nov 2021 AR holdout 1,490.6 m3/s on 12,544 m3/s peak; Apr 2026 holdout 1,202.2 m3/s, r = 0.9523) and Vancouver discharge RMSE to 399.9 m3/s (-6.1% vs v1.5.0 425.9, r = 0.8924; Nov 2021 AR 507.4 m3/s) with 0.0 m3/s Flushing Channel reverse leakage and post-2018 Dairy Creek active, while slashing Kalama/St Helens high-water timing MAE from 96/64 min to 15.6/17.4 min (centered tide 0.157, 0.152, 0.146, 0.168 m). SF Bay-Delta held 2,249.2 uS/cm 5-station salinity, 0.0362 m Richmond stage (0.0613 m Apr 2026), 0.3426 m SF Bar waves, 14.12 NTU storm mud, and -53.9% Suisun SMSCG gate skill.

## Physics

Attaching single-counted lateral tidal-prism storage (Baker/Youngs intertidal flats, Sturgeon & Vancouver Lakes, IJsselmeer/Markermeer/Zwarte Meer, Jamaica & Newark Bays) increases effective wave-propagation capacitance dA_s/deta while conserving volume across gated culverts and target-level sluices: on the Columbia, added lateral capacitance accelerates upper-estuary phase alignment (cutting Kalama/St Helens high-water timing lag from 96/64 min to 15.6/17.4 min and Port Westward flow error to 1,952 m3/s) while introducing slight range attenuation under fixed n = 0.026.

## Prediction

Across all 4 live regions on the 14-day bakeoff and 4 sealed holdouts: NY Harbor beat NOAA Harmonics by 60.6-63.3% at The Battery (0.092 m centered, r = 0.945 in Kill Van Kull ADCP); Rhine-Meuse held core tide delta to 0.0025 m while scoring 0.044 m at Lelystad, 412.0 mg/L Rotterdam chloride, and 0.039-0.075 m centered RMSE during Storm Ciaran; Columbia cut Port Westward & Vancouver flow errors to 1,952 & 400 m3/s (1,202 & 1,491 m3/s on sealed holdouts) and Kalama/St Helens crest timing to 15.6-17.4 min; and SF Bay-Delta held 2,249.2 uS/cm salinity and -53.9% Suisun gate skill.

## Decision

Tag and deploy Release v1.6.0 across all four live shipping regions (sf-bay-delta, rhine-meuse, columbia, ny-harbor) with full 16-file SHA-256 provenance and updated public 14-day scorecards.

## Limitations

Adding 73.2 km2 of single-counted intertidal/lake prism on the Columbia without retuning Rhine-Meuse's transferred Manning n = 0.026 slightly damps centered tidal range (+1.8 to +3.5 cm RMSE vs v1.5.0, tying 3D SSCOFS at Skamokawa 0.152 m while trailing by 1.1-1.8 cm at Kalama/Astoria/St Helens even as high-water timing improves by 47-80 min and mainstem flow errors drop 6-14%).

In Kill Van Kull (n06010), 1D cross-section-mean velocity scaled by 1.22 tracks phase at r = 0.9451 (0.288 m/s RMSE) but underpredicts mid-strait surface ADCP RMS peak speed (0.230 vs 0.490 m/s) because Bergen Point bend jetting concentrates flow into the central shipping trench; and during Jan 2023 moderate California floods (1,507 m3/s Yolo Bypass), Tisdale Weir overflows below Fremont Weir's 1,560 m3/s threshold are underpredicted (166 m3/s modeled).

## Reproduction

Check out git tag v1.6.0, verify all 16 SHA-256 fingerprints against frozen_v160_sha256 in tools/validation/v160_completeness_and_severe_weather_20261210/evidence/c98_v160_grand_14day_4region_bakeoff.json, and run cargo test --release && pytest && python -I tools/lab_notebook.py --check.

## Record history

- 2026-12-10 · Unsealed C97 4-region holdouts once and completed C98 frozen Release v1.6.0 14-day all-4-shipping-regions reality and incumbent bakeoff.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210.json)
