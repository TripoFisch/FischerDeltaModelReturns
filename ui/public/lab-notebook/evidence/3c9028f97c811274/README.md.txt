# What changing the river did to salt downstream

Three paired conductivity studies on December 27, 2026 UTC. Sturgeon 2.1.2 revision `511623e1969e0cfd3aa880995c5d1310c82f4379` with local watershed repairs. The best alternative on average improved all five reporting withheld gauges and failed on days 3–10. We kept the operational boundary unchanged.

## One storm and three alternatives

From November 19 at 12 UTC through December 3 at 08 UTC in 2026, change only the discharge at node 330 after the forecast starts. Compare the [original storm](../bay_november_20261227/README.md) to three earlier water experiments. Mean holds the previous complete 25 hours at Freeport. Frozen propagates the measured changes from [Verona and Fair Oaks](../bay_inlet_20261227/README.md) and then holds their final values. Relay includes Wilkins and Colusa before returning to the mean as described in the [finite pulse experiment](../bay_finite_wave_20261227/README.md).

The table shows mean absolute and RMS errors in µS/cm for daily average conductivity at the same times. Each day with at least 48 quarter-hour observations gets one vote. All 166 station-days had a prior reading within six hours of issue. The last day contains 20 hours. Earlier measurements may have been revised after issue. This test cannot establish live skill or a win over DSM2 with different inputs.

| Forecast | 58 withheld days | 108 input days |
| --- | ---: | ---: |
| Hold gauge reading | 792.8 / 1,062.2 | 163.7 / 312.1 |
| Original initialized | 747.5 / 1,064.9 | 162.2 / 352.3 |
| Mean initialized | 743.3 / 1,018.0 | 194.9 / 470.2 |
| Frozen initialized | 646.8 / 831.1 | 153.7 / 360.4 |
| Relay initialized | 659.3 / 912.0 | 178.2 / 432.1 |

Without the initial analysis, withheld mean absolute error was 800.9 in the original, 853.4 under mean, 723.2 under frozen and 762.0 under relay. The eight input sites scored 212.4, 268.5, 214.1 and 248.3 respectively. The analysis used eight of 35 configured stations, the only eight with eligible target days. There were no usable withheld days at Bacon Island, Middle River or Prisoners Point. First Mallard was outside this scoring panel. The Sacramento station at Mallard Island is a different site.

## Why an overall gain was insufficient

Frozen reduced initialized mean absolute error at Collinsville from 1,142.7 to 915.0, Emmaton from 465.6 to 415.2, Antioch from 977.0 to 831.0 and Jersey Point from 228.1 to 190.6. Port Chicago hardly changed at 1,191.6 to 1,190.1. At withheld stations on days 11–14 the error fell from 1,420.5 to 596.3. The final partial day fell from 1,496.7 to 584.3. On days 3–5 error rose from 410.0 to 633.6 and days 6–10 from 552.6 to 732.9. Every alternative exceeded the five percent limit in both groups of days.

Among the input sites frozen improved Grizzly Bay from 836.5 to 816.1 but worsened Holland Cut by 23.3% and Turner Cut by 6.9%. Relay worsened Grizzly Bay by 23.8% and Port Chicago by 9.4%. The next useful question concerns the timing of freshwater reaching the Delta. Neither a single constant inflow nor a single sustained change can represent the whole storm here.

## Water, salt and reproduction

All saved local flows, volumes and external inputs exactly matched the corresponding water experiment. Each of the 378 effective inputs including concentrations and verification readings matched the reference, as did the branch state, original initial state, analysis cutoff and intervention. The conductivity-volume analysis removed 282,796,676,117 in the ledger units. The largest absolute unaccounted fraction of final content was below 0.000000144 across free and analyzed runs. This tracks conductivity times water volume. It is not a direct mass of dissolved salts.

From the model root run `PYTHONPATH=python python -B tools/validation/bay_inlet_salt_20261227/verify.py` with NumPy. To repeat the numerical experiment in a clean research directory use `transport.py SNAP METHOD` with the verified nov19-frozen package, previous hydraulic files and the methods `mean`, `american` and `relay`. Keep the original inputs and native extension. The paired score file contains station and lead errors, losses, both budgets and input digests. Individual transport receipts include starting and final hashes.

Three single-thread processes on the research guest took 352 seconds and peaked at 3,794,153,472 bytes. All 53 files passed verification before and after. Manifest SHA256 `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`, driver `e631cb5d35d28eea3bec73d253975c876cd83a28bdc916235cd43d725ece711a`, native `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. Both computers verified the results. The second guest check included 91 regression tests and took five seconds with peak memory of 100,544,512 bytes.