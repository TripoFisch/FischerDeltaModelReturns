# Do the table gains survive the active tidal exchange calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/storage-pool-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A revised stage table reduced storage error by 95.5% against the surveyed ground, and improved the amount exchanged over a tide. Its effect on water level was under half a millimetre. It did not fix the shoreline.

## Question

The export guard allows the tighter volume table at McCormack-Williamson. Does improving the stored volume table change real exchange dynamics or just correct a constant storage offset?

## Method

Keep all original node links, installed gates and the measured 2025 BEN forcing in the isolated pool. Change only the exported area table. Compare unmodified levels and volumes at every step and measure native storage departure from the directly integrated cell volume at that same level. Require exact reproduction of the original run before using the comparison.

Run the two guarded alternatives and original at 300 and 150 s steps, capture any failure, integrated mass residual, differences in simulated stage, individual opening flow and volume, peaks and the February image. Compute depth-sum storage changes across 1, 6 and 24 hours using each candidate's own simulated stage and compare to its modelled water exchange. Exclude the initial steps when a complete interval is unavailable. Show full-period results without masking poor intervals.

Test a no-change case at any fallback sites by preserving original exported rows exactly. Permit a research-only compression option only if the selected method preserves mass and reduces storage errors and typical errors in change at both steps. No automatic adoption without a network test and independent real observations. No weather, channels, gauges or weirs may be tuned.

## Measured

Stored volume, level, budget, 1 to 24 hour volume-change error, opening flows and footprint, guard fallback identity.

## Results

Both original runs matched the earlier isolated-pool evidence exactly. The two candidates changed only the area ordinates in the exported table. At 300 seconds per step, mean absolute storage discrepancy against the surveyed cells fell from 16,526 to 735 m³ with the volume-first table and to 6,693 m³ with the slope alternative.

The volume-first table reduced mean discrepancy in the change of stored water from 461 to 390 m³ over one hour, 1,699 to 525 m³ over six hours and 713 to 470 m³ over 24 hours. The 150-second results agreed within 1 m³. The slope alternative improved all three intervals as well.

Peak storage moved from 17,270,834 to 17,251,592 m³ with the volume-first method. Despite a maximum level change of only 0.443 mm across the two runs, instantaneous node discharge differed by up to 3.72 m³/s. No discharge observation adjudicated that difference.

All six simulations completed. Absolute peak cumulative water imbalance stayed below 0.002 m³. Each level-based map still marked 209 more cells wet than appeared open in the image. For every rejected survey and method, the original rounded table fingerprint was preserved. All results matched on repetition.

## Physics

The reduced errors in changes over time show that the table improved the shape of the storage curve, beyond correcting an offset. The effect on stage was too small to explain the open-water disagreement.

## Prediction

This is agreement with the recorded survey under imposed water levels. A coupled hydraulic run, an independent stage record and real flows are still needed. No forecast score was changed.

## Decision

Retain the guarded method for offline hydraulic comparisons. Keep the deployed table and shoreline unchanged. The remaining scientific priority is independent water-level and exchange validation.

## Limitations

The model is isolated under common prescribed head. Better consistency with the stored terrain is not a test of local river elevations and cannot establish live skill.

## Reproduction

Use the same paired input directories as mccormack-live-pool-20261230. Include the survey.py, minimax.py, guard.py and pool.py study directories on the existing Python path. Run python tools/validation/storage_pool_transfer_20261230/transfer.py ARCHIVE SUPPORT. Compare with transfer.json.

The first three flow columns correspond to nodes 258, 260 and 449. The following eight are individual devices. Model-minus-direct volume changes are evaluated on all complete 1, 6 and 24-hour intervals at each simulation's own water level.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The original two simulations reproduced exactly before evaluating the alternative tables. No current model input was overwritten.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/storage-pool-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/storage-pool-transfer-20261230.json)
