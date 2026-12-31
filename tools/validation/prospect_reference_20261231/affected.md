# How to interpret earlier comparisons

**Status.** The old DSM2 numbers still describe their particular historical run. They describe a different run from the source of the newer Sturgeon hydraulics on five starts. The error against field measurements and the differences between Sturgeon perturbations that share one control are unchanged. Use this study for matched hydraulic inputs.

## Origin of the difference

- [The earlier seasonal trial](../bay_miner_seasons_20261227/trial.py) saved original Sturgeon and DSM2 from one materialization. That original pairing is unaffected.
- [The later water generator](../delta_quality_paths_20261230/catalog.py) used the archive built for November 19 on five earlier dates. [The November generator](../delta_heat_mud_20261230/water.py) did the same for November 19. Those original input files predate many changes. Their outlet and gate data are historical, not six real forecasts issued at the time.
- [The first fork projection](../delta_shear_transfer_20261230/fork_project.py) took Sturgeon flows from this second collection, and the DSM2 rows from the earlier seasonal replay. The timestamps, station identities and channel pairs were correct. The starting states differed. The later supplementary fork comparison found the same older DSM2 data and checked its own heritage correctly. That separate check could not establish shared forcing with the changed Sturgeon trajectory.
- The same-file comparison changes the DSM2 rows only. The weighted variant gives the later endpoint 60% and the earlier endpoint 40% in each five-minute interval. It cannot recover unknown adaptive DSM2 substeps. It is a sensitivity, not a second independent run. Sturgeon uses its accepted step intervals. The change to exported Clifton Court direct pump time weights is isolated from river hydraulics and is checked independently.

## Which studies to read with that caveat

For September 3, October 3 and November 2, 2026, apply the caveat to statements about the shared inputs of the newer Sturgeon run and DSM2, including historical numbers in supporting files.

- delta-shear-transfer-20261230, delta-shear-attribution-20261230 and delta-shear-alternatives-20261230, for the northern fork subset.
- sutter-meter-location-20261230, sutter-meter-physics-20261230 and sutter-head-budget-20261230.
- fork-impedance-20261231, fork-network-20261231, fork-supply-20261231, fork-inflow-20261231, fork-heads-20261231, fork-blend-20261231, fork-work-20261231 and fork-downstream-20261231.
- prospect-storage-20261231, prospect-passage-20261231, prospect-taper-20261231 and prospect-transfer-20261231. In the last of these studies the issue extends to August 19 and October 18. The original November 19 DSM2 series already used matching inputs.

The original seven-gauge screen is in original_mask.csv. There dsm means the earlier comparator and same means the common file. In pooled.csv and starts.csv dsm means the common file and legacy is the older comparator. The later three-start screen appears as original and its October and November subset as original_later. The other aggregations retain their definitions in [the transfer protocol](../prospect_transfer_20261231/plan.md). Stage errors are metres and discharge errors are cubic metres per second. A negative difference in margins.csv is favorable to Sturgeon. The study does not rescore special endpoint substitutions, energy diagnostics, individual gate states or every station-location alternative. It establishes no new result for salt forecasts or the public head-to-head scorecard.
