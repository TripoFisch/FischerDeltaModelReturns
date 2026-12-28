# Salt and water in Old River and the Mallard branches

December 28, 2026 UTC · Bay–Delta · Internal historical experiments, Sturgeon 2.1.2 plus local changes

## What is still wrong?

At Bacon Island the simulated water was too salty on average. The model also lost a lot of salt at both marsh gauges in the later November replay. An earlier November start did **not** show the same sustained loss. In all four Old River periods and at both marsh gauges in both November periods, keeping the most recent reading gave a smaller full-window root mean square error (RMSE) than the respective control. These are station comparisons. A point measurement cannot resolve the full reach or prove the direction of flow.

| Start in 2026 (UTC) | Control at Bacon Island | With Holland Cut | Hold last | Matched readings |
| --- | ---: | ---: | ---: | ---: |
| Sep 3 | 44.63 | 44.57 | 41.36 | 1,344 |
| Oct 3 | 192.55 | 190.26 | 100.80 | 1,343 |
| Nov 2 | 123.73 | 116.90 | 53.18 | 1,344 |
| Nov 19 | 171.22 | 161.69 | 19.72 | 306 |

Conductivity errors above are in µS/cm. All four control runs used the paired Highway 4 and Victoria Canal rule. Missing Highway 4 readings prevented the update on October 3 and November 2. The model still ran on those dates. They are valid for the separately tested Holland Cut input, which was available on every start.

| Station | Start | Control | Wider start | Hold last | Prior 25-hour mean | Readings |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| First Mallard | Nov 2 | 1.126 | 1.133 | 1.117 | 0.877 | 1,332 |
| First Mallard | Nov 19 | 1.092 | 1.090 | 0.345 | 0.705 | 1,310 |
| Second Mallard | Nov 2 | 1.615 | 1.622 | 1.008 | 0.951 | 1,344 |
| Second Mallard | Nov 19 | 1.607 | 1.607 | 0.534 | 0.570 | 1,328 |

Marsh RMSE is in practical salinity units (PSU). The earlier reserve control profiles match exactly. First Mallard supplied the initial observations. Second Mallard supplied no start data. Both use the existing projected sensor locations. Unknown point placement and depth limit interpretation.

### What moved the salt?

We integrated what actually crossed each monitored channel end at every transport substep. In a period starting at concentration C, incoming water contributes (incoming tracer − C × incoming volume) / final volume. Selective export contributes (C × outgoing volume − outgoing tracer) / final volume. A third term accounts for any error in water or tracer balance. All three quantities together equal the change in the volume-weighted channel average. Tracer here means conductivity times water volume. It is not a salt mass in kilograms.

Each 25-hour period uses its own starting concentration. Aggregates are recomputed from the combined fluxes. Contributions across periods with different reference concentrations cannot simply be added. The interior group includes both sides of internal passages as well as local gains and withdrawals. Only the net at each external junction is interpreted as exchange with the rest of the network. Individual donor contributions at nodes 72 and 97 are shares of the mixed supply and cannot be added again to the junction totals.


- Across 35 Old River channels, the first 25 hours at node 72 added 9.80 and 16.10 µS/cm on the two fully initialized starts (September 3 and November 19). Node 97 added 3.99 and 31.62. At node 97, channel 115 contributed +7.45 and +53.54 before export. In the next twelve complete cycles combined, node 72 changed sign between dates (−370.74 and +59.73). Node 97 continued to add salt (+635.16 and +31.34). On November 2 without the paired initialization, the later net from 97 was negative. A permanent adjustment to either junction is unsupported.
- In channel 489, the First Mallard first-cycle change was −1,125 µS/cm on November 2 and +730 on November 19. The net contribution from junction 398 reversed too (−2,665 and +3,717). Over the next twelve cycles First Mallard gained 1,602 and lost 5,378. On the later date, net loss at 398 outweighed a large gain at 373. The two ends of channel 490 also show large opposing transfers. The first-tide change does not predict the later drift. Neither monitored branch has a direct tidal storage term at its ends. Storage on channel 491 and approach mixing remain active in the controls.
- The original marsh budgets flagged three distinct 25-hour channel periods above 1 ppm. A 4.78 m³ water discrepancy at Second Mallard during block seven on November 2 contributed only +0.42 µS/cm. The other reported flags there for overlapping longer bands include that same event. Tracer closed within the threshold. The complete budgets, tail periods and interior terms are in `budgets.json` and the original sign-separated port arrays are in the six river and marsh archives.

### Which changes earned their place?

| Experiment | Evidence | Decision |
| --- | --- | --- |
| Keep a forecast restart independent of its children | With the old copy routine, the first child changed the untouched sibling's stored conductivity by 347.29 µS/cm in the November 19 replay. The next run differed from an independent copy by up to 77.82 in a channel cell and 0.93 at the Second Mallard point. Copying both the storage array and split counters removed those differences exactly. The first child was unchanged. | Keep the restart repair locally. This addresses reused snapshots. Independently started runs do not gain forecast skill from it. |
| Widen the Old River start using the previous inflow pulse | Bacon Island RMS fell from 84.02 to 83.85 µS/cm over 1,650 samples on the two supported starts. | Reject. Gain below the required 5%. |
| Widen the First Mallard start the same way | RMS rose from 1.1090 to 1.1116 PSU. November 2 worsened. | Reject. |
| Let transport carry the preceding 25 hours of Holland Cut readings | Bacon Island improved on every start. Pooled RMS fell from 137.52 to 133.81 µS/cm and absolute error from 121.03 to 116.75. Highway 4 first-48-hour RMS rose from 8.97 to 10.43 in September. | Reject. A 2.7% gain falls short and a guard gauge worsened by 16.2%. |
| Solve the flow equations to 0.000001 m instead of 0.0001 m | November channel periods over the water threshold increased from 497 to 880 out of 15,484. The change in pooled RMS was under 0.00001 PSU at each marsh sensor. | Reject. More iterations did not fix the error. |
| Integrate water over each accepted solver interval | All 798 flagged channel periods cleared in 30,968 checks. The largest relative increase in any supported gauge-band RMS was 0.00641% or less. | Retain locally as a numerical repair. No claim of a material improvement in forecast accuracy. |

### Why the water balance failed

Occasionally the nonlinear hydraulic solver needs to replace one five-minute step with shorter steps. The channel transport code was estimating all five minutes from just the outside flow values. If the middle deviates from the line between them, that estimate misses water. Tightening convergence shifted the occasions when this happened.

We now record each accepted interval of a divided step. The transport driver combines the left and right flows with the time weights used by the hydraulic solver, then averages the results by duration. It also handles pool openings, time-varying inputs at nodes and the direct pool sources that use right endpoints. Flooded-area counters already record integrated water and remain unchanged. The hydraulic equations, iteration settings and operating rules are unchanged.

| Start | Divided steps after issue | Channel periods over 1 ppm before → after | Largest single-step relative discrepancy after, ppm |
| --- | ---: | ---: | ---: |
| Sep 3 | 0 | 0 → 0 | 0.140 or less |
| Oct 3 | 2 | 301 → 0 | 0.129 or less |
| Nov 2 | 1 | 199 → 0 | 0.146 or less |
| Nov 19 | 1 | 298 → 0 | 0.130 or less |

All four divided steps used two 150-second intervals. A separate five-section channel test forces unequal intervals. These are numerical checks, not 30,968 independent events. A channel period is one channel over one 25-hour block or the remaining tail. Each original transport water hash matched when reconstructed from the same hydraulic run using the old conversion. Unsplit rows were identical. Both marsh gauges and all eight guard gauges were checked. The worst single-step November 19 error was 864 ppm before repair and under 0.13 ppm afterward.

This repair applies to the stepped, operated solver when it supplies point records and the matching compiled extension. Older native builds and archives without intermediate flows retain their original averaging. Rebuild the extension before using the new handoff. No issued forecasts or frozen experiments were revised. The alternative salinity inputs and tighter tolerance were kept out of the model.

### How to read the comparisons

The historical windows began September 3, October 3, November 2 and November 19, 2026. The first three replay 336 hours with later boundary data. The fourth has a sparse archive and ends after 332 hours, with only 20 hours in its last day. Measurements were matched at exact quarter-hour targets, with gaps left empty. An earlier observation timestamp cannot establish when it was available operationally. The eight guard gauges never supplied initial data. The marsh uses reserve observations on both November starts. The river and marsh controls isolate different initial updates. No single portfolio score combines them.

For each eligible gauge we report RMS error, signed model-minus-observed bias, mean absolute error and counts over hours (0,48], (48,120], (120,240], (240,336], (312,336] and the full window. Day 14 overlaps the last band. A comparison needs at least 24 readings per band. The hold uses the last reading within six hours through issue. The 25-hour reference uses at least 23 whole UTC hours with the latest within three hours. Pooled errors weight the matched samples at a single gauge. They are sensitive to the sparse November coverage. The analysis measured skill against observations and these simple alternatives. DSM2 is N/A because no matching forecasts with the same issue and target times were available here. Past December comparisons cannot be substituted.


## Reproduce and verify

Start with the eight dated plans. The reports, paired observations, projections and budget arrays are small enough to check without a solver, network connection or private database. In this folder use Python with NumPy and pytest.

```sh
python -B score.py --check
python -B budget.py --check
python -B follow.py --check
python -B judge.py --check
python -B -m pytest -p no:cacheprovider -q test_tidal_flux.py
```

`scores.json` contains the two widening experiments. `arrival-scores.json` covers Holland Cut and `precision-scores.json` covers the two Newton settings. `adaptive-scores.json` checks for harm under the repaired water handoff. `isolation.json` compares repeated children with an independent copy. Each date and area has a JSON input and run receipt alongside a NumPy archive. Entries include skipped updates, hashes, station order, UTC seconds, baseline support and balance checks. The river and marsh archives store gauge units in the paired readings. Raw flux arrays use m³ and µS/cm × m³. Each row in `ports` identifies a channel and node. The four `flux` columns are inward and outward volume, then inward and outward tracer. The signed budget report includes the separate partial block. The wider start and Holland Cut tests are independent alternatives to the original controls.

Full replays require the offline 2.1.2 sources and local research inputs identified in `receipts.json`, the historical station and structure files from the sibling studies and a native build for each solver version. The frozen inputs are not bundled here. Use an isolated checkout and an empty private working directory. Run scripts by path. The working directory holds temporary restart files. Only use caches created in that same trusted workspace.

1. With the earlier source and extension, run `warm.py PACKAGE CASE` and `early.py PACKAGE CASE` once per start. The first three use frozen-20261204. The fourth uses nov19-frozen. The case names are sep03, oct03, nov02 and nov19. Each package has 53 file checks. The early run captures the branch 25 hours before issue, then matches the original control state at issue.
2. Run `replay.py CASE river control` for all four. Use `extend` in place of control only for sep03 and nov19. Run both variants on `marsh` for nov02 and nov19. Run `isolate.py` and `extract.py` and compare the resulting archives. Then run `arrival.py CASE` at all four starts and `precision.py PACKAGE CASE` at the November starts.
3. In a separate build with the retained fixes, run `adaptive.py PACKAGE CASE` on all four. Use a fresh output directory for new results. The scripts refuse to overwrite several archived outputs. Move those archived outputs aside in the disposable checkout before repeating the corresponding runs. Compare numerical arrays and input hashes, allowing for differences in run time and serialized temporary cache digests.
4. Use the verification commands above. The numerical tests include ordinary steps, several unequal intervals, storage change, openings, a standalone pool, external sources and snapshot isolation. The full original code for snapshot copying and the before/after changes for the adaptive handoff are preserved within the evidence. Existing historical reports remain tied to their own original revisions.

Next priority is to measure the salt content of the incoming water on both sides of junction 398 and at Holland Cut through a full reversal. The stronger downstream response in November and the September loss at Highway 4 argue against a single wider correction. Independent observation timing and water levels would help distinguish wrong supply from a wrong flow direction.

