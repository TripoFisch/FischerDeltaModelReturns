# One overflow, three ways to solve it

The physical decision stays negative. Strictly solving the same crest law makes the numerical test usable. It also shows that much of the earlier apparent improvement came from connecting the wetland, not from crest flow. There is no operational solver patch in this study.

## What changed?

The trial modifies only an isolated copy of the solver. It applies one extra acceptance check near a dry crest at the unchanged global tolerance, with and without changing the Newton equation. The ordinary no-crest path remains unchanged. The old and new builds each passed 32 Saint-Venant tests. Station projections reproduced byte for byte on all original controls, including the four rejected numerical outcomes. The activated private build exactly reproduced the six mapped no-crest cases.

The unmodified crest required 221.30 CPU seconds for six starts and seven saved subdivisions. Guarded, direct and local required 222.69, 224.28 and 226.45 seconds, with thirteen, eleven and twelve subdivisions. Times include operating the model on the shared low-priority research slice. They exclude compilation. Small cost differences do not support a speed claim. Device discharge now agreed with the physical law within 0.0000001 m³/s throughout the accepted tests. The old coupled trace deviated by as much as 0.06590 m³/s in the balance screens.

The three new trajectories agree on the decision. They are not interchangeable instantaneous predictions. Differences between accepted methods reached 0.00819 m³/s at the device, 0.000058 m at its sides, 5.36 m³/s in modeled station discharge and 0.00033 m in modeled station stage. Convergence tests apply within each simulation. Different solver subdivisions and iterations can change later states. Keep numerical.csv and each separate projection digest. Do not average runs or infer a geometric difference from those discrepancies.

## Where did flow improve?

Discharge root mean square error in m³/s. All columns use the same observations and the same archived forcing. Original means the native production geometry replay. DSM2 is the archived reference on identical support. Mapped is the experimental connection without a crest. Guarded includes crest and submergence. The two other crest methods gave the same scientific decision. See pooled.csv and high.csv for the complete figures.

| Gauge | Original | DSM2 | Mapped | Guarded |
| --- | ---: | ---: | ---: | ---: |
| Delta Cross Channel | 49.61 | 50.80 | 53.54 | 53.62 |
| Freeport | 120.37 | 120.42 | 117.96 | 117.88 |
| Below Georgiana | 69.88 | 69.99 | 69.12 | 68.94 |
| Georgiana | 18.90 | 18.93 | 18.98 | 18.99 |
| Miner | 98.73 | 98.72 | 35.82 | 36.67 |
| Ryer Ferry | 567.51 | 567.81 | 481.21 | 480.69 |
| Above Delta Cross Channel | 73.00 | 73.15 | 75.54 | 75.49 |
| Shag | 94.95 | 94.95 | 95.05 | 95.05 |
| Steamboat | 41.55 | 41.60 | 41.61 | 41.64 |
| Sutter | 48.02 | 47.98 | 34.65 | 34.31 |

The table pools eligible October and November starts, with fewer windows at some sites. All ten levels improved against the original geometry. Only five of ten flow series improved against it. Sutter’s average absolute twice-daily timing miss fell from 59.3 minutes to 51.2 with mapped geometry alone and 48.7 with the extra opening. Miner went from 15.3 to 3.5 and then 3.8 minutes. Four later windows were previously seen. Applying the connected wetland to the earlier two windows as a falsification test sent Miner from 24.55 to 126.22 m³/s, with or without the crest. Dated operations are essential.

## Rebuild under controlled conditions

Use the frozen six-start prospect-reference, prospect-gate-check and prospect-spur study archives and import paths, a separate build directory and a new empty run directory. Keep the exact snapshot manifest, toolchains and locked dependencies. Build with private_build.py SOURCE BUILD baseline and repeat with diagnostic. Run device_run.py BASE REFERENCE PRECISION BUILD RUNS METHOD 08-19 09-03 10-03 10-18 11-02 11-19 in a fresh process per method. Run baseline_matched, baseline_crest and active_matched before the three interventions. Keep the six open starts and prior masks unchanged. Run grade_coupled.py PRIVATE LAB216 BUILD RUNS PRECISION SPUR_SCORE NEW_OUTPUT after sealing all trajectories. Copy only aggregate CSV and JSON from the new output and build directories. Run verify_coupled.py with the sibling studies on the import path.
