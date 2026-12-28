# Can the arriving river signal help Sutter and Steamboat Sloughs?

Three registered studies, December 27, 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the preceding local watershed fixes. Use the same development storm as [the earlier experiment](../bay_november_20261227/README.md). Start November 19 at noon UTC and stop December 3 at 08 UTC after 332 hours. The last day has 20 hours.

## Branch gains and losses

Flow RMS error in m³/s. Only original Sturgeon and DSM2 share the supplied river forcing. The other Sturgeon runs change the future Sacramento inflow at node 330. They show the importance of the forcing. They cannot demonstrate a competitive forecast win. Each row uses the same exact measurement times for all columns. Hold keeps the latest gauge reading and mean uses a single pre-issue 25-hour Freeport average for the entire inflow.

| Gauge | Pairs | Original | DSM2 | Hold | Mean | Verona | Plus Fair Oaks | Entire network |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Freeport USGS | 1328 | 218.46 | 218.46 | 152.91 | 109.01 | 113.98 | 113.70 | 128.81 |
| Sutter | 1323 | 52.25 | 52.24 | 21.54 | 41.80 | 35.89 | 35.92 | 35.67 |
| Steamboat | 1327 | 53.97 | 53.99 | 94.62 | 36.41 | 34.61 | 34.60 | 36.10 |
| Sacramento | 1251 | 128.86 | 128.82 | 142.22 | 81.01 | 82.25 | 82.15 | 88.21 |
| Three branches together | 1246 | 219.24 | 219.23 | 248.09 | 132.97 | 126.80 | 126.67 | 136.25 |
| First Mallard | 1328 | 17.38 | 17.37 | 11.22 | 17.36 | 17.36 | 17.36 | 17.37 |

Using Verona plus Fair Oaks reduced Sutter sign mismatches from 80 under the mean to six, and Steamboat from 143 to 125. The sum improved in RMS against the mean yet worsened in mean absolute error from 100.77 to 102.46. On days 1–2 the supplied inflow won at the fork, 84.90 versus 138.69 for Verona plus Fair Oaks. On days 11–14 the mean won, 81.83 versus 125.32. A wave already in flight carries useful information for a limited time. Freezing its terminal value for the rest of a storm can still cause a large error. First Mallard retained 1,151 sign disagreements in every hydraulic solution. Keep the trials out of operational settings.

## Water and time

Use the [confluence study](../bay_confluence_20261227/README.md) at five-minute resolution. Add changes from each delayed input relative to its prior 25-hour mean, on top of 363.37 m³/s measured at Freeport. The resulting quarter-hour samples reproduce each of the 13 previously computed blocks. The final inflows were 420.5, 419.8 and 449.1 m³/s. Relative to the original, these remove 115.22, 115.98 and 85.36 million m³ respectively, against 181.22 million for constant mean. Integrate forcing changes with the solver’s 0.6 weighting and modify both flow inputs consistently.

The 2,065 saved timestamps through issue match exactly in discharge, channel storage and laterals. All saved volumes were positive. For the control volume between channel midpoints, count half of 414, 379, 383 and 421, all of 415–420, and lateral flows at nodes 335–341. Residual RMS ranged from 0.00726 to 0.00744 m³/s with peaks below 0.452. Only this local balance was checked. The two Freeport feeds had 1,229 identical simultaneous readings.

## Reproduction

Run `PYTHONPATH=python python -B tools/validation/bay_inlet_20261227/verify.py` in the model Python environment with NumPy. Keep all neighboring study data in place. For full solutions run `solve.py SNAP METHOD` from an empty work directory in the bounded research unit with SNAP the read-only nov19-frozen archive. Run the three methods `verona`, `american` and `combined` once each. Reuse the original 553-channel driver and matching native extension. The driver stops after hydraulic capture. No salt or ecological forecast was evaluated here.

The guest checked all 53 frozen files before and after the three parallel runs. They took 82 seconds together and peaked at 2,066,989,056 bytes. The manifest SHA256 is `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`, the native library SHA256 is `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29` and the driver SHA256 is `e631cb5d35d28eea3bec73d253975c876cd83a28bdc916235cd43d725ece711a`. The individual receipts name input and output digests. See `response.json` for the complete lead bands, biases, sign counts and storage checks.

The workstation and guest both reproduced the scores. The second guest check included 82 regression tests and took eight seconds with peak 133,345,280 bytes.
