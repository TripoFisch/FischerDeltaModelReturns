# One retained hour: original face versus coarse current

Protocol frozen before the comparison: `one-hour-remap-plan.json`, SHA-256 `e1dac89f2c5b4d181017a3f117bc2777edd1cad3d849b07477298fa540ec199c`. The hour is 2026-11-25 15:00 UTC, the already-inspected retained SFBOFS template. Locations, Bay ownership, physical Gate flags, source-node mappings and barycentric weights are unchanged from the existing Bay contest. No observation velocity values are used.

All 420 Bay-owned grid points were retained. Exhaustive fine-triangle containment finds a native face for 416. Four absent IDs (`1695, 2368, 2502, 2582`) are explicitly retained in the result; all four lack a finite radar observation at this hour. There are **no exclusions among the 209 radar-finite Bay points**, including all 52 finite near-Gate points. No fine/coarse wet-depth exclusion occurs. The near-Gate box is exactly the existing study's 37.72–37.90 N, 122.65–122.40 W; its 71 grid points include two of the four native-face absences.

| Radar-finite locations at this hour | Original/common count | Coarse 2 m minus native-face 2 m, vector RMS (m/s) | Native-face 2 m minus native top layer, vector RMS (m/s) | Coarse 2 m minus native top layer, vector RMS (m/s) |
|---|---:|---:|---:|---:|
| All Bay-owned | 209/209 | 0.013531 | 0.006334 | 0.015106 |
| Near Gate | 52/52 | 0.021882 | 0.005727 | 0.021992 |
| Near Gate, inside physical Gate | 13/13 | 0.028784 | 0.006948 | 0.029439 |
| Near Gate, outside physical Gate | 39/39 | 0.019033 | 0.005257 | 0.018867 |

The largest remapping difference among the 52 observed near-Gate points is 0.093563 m/s (95th percentile 0.046222 m/s). Over all 69 commonly supported near-Gate grid points, including radar-missing locations, remapping RMS is 0.028422 m/s. Both supports and every retained vector are reported, so the observed subset cannot hide unavailable native cells.

**These are operator differences, not errors against reality.** Native values are the original containing face's stored velocity, with its own sigma/depth overlap for the 2 m view; they are not an invented nodal velocity field or claimed point truth. Existing coarse values include patch averaging and barycentric interpolation. The top-layer versus 2 m difference separates vertical averaging from spatial remapping at this hour. Neither a lag nor rotation nor gain was fitted. Rounding sigma interfaces to the existing extractor's six decimals changes source-face surface components by at most `1.052e-8 m/s` here.

The measured distortion is modest at this hour, but this does **not** identify its contribution to the previously reported 14-day radar RMSE, prove an observational improvement, or rule out larger phase-dependent coarsening effects. No subtraction or percentage attribution against that differently supported/time-aggregated error is valid. A multi-hour native-source comparison would be a separately declared experiment.

`one-hour-remap-results.json` contains all 420 locations, fine face IDs, fine and coarse depth checks, original flags, three vector definitions, all support exclusions and the complete summaries. `one_hour_remap_probe.py` reads the retained original template/cache without modifying it; the source files' hashes are checked before and after. `one_hour_remap_packet.py` is the exact executed source with its frozen request embedded, retained for audit. There is no new provider download or production change.

Offline arithmetic reproduction is available without the original model files:

```sh
python reproduce_remap.py DIRECTORY_CONTAINING_THIS_PACKAGE
```

It verifies request identity, all 420 point records/support flags and 144 summary scalars; maximum arithmetic discrepancy is `3.47e-18`. It does not independently decode the original NetCDF and is not a second-reviewer claim. Re-running original extraction requires the retained 56.6 MB source template and matching cache/mesh with the hashes in the plan; those files are not duplicated in this compact supplement. Original Bay contest source, input archives, score files and manifest remain unchanged.
