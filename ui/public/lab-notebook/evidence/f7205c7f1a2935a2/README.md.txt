# Temperature checks on a single November Delta replay

These are research diagnostics at the local bac46efdc checkpoint. The six CDEC station series use event sensor 25, already converted to degrees Celsius by the CDEC adapter. The independent checks refer to station identities absent from the temperature inflows. Independence of site does not imply that measurements over time are statistically independent. No coincident DSM2 QUAL temperature field was available in the frozen hydraulic issue directory.

## What can be checked offline

Run `python tools/validation/delta_temp_checks_20261230/checks.py -v` with NumPy. It exercises the join, time edges, failure on unmatched pairs, station totals, and the controls for the weather experiment. Results and input hashes are in this folder. The numerical replay also needs the frozen November archive. The raw archive and large solver outputs remain private on the compute server.

Both studies share a UTC target window beginning one quarter after 12 UTC on November 19 and ending at 08 UTC on December 3. Day 1 includes the sample exactly 24 hours after issue. Day 14 has at most 80 quarters. All results use exact timestamps. A missing row contributes neither zero error nor a persistence win. The past reading used for comparison is the latest available by **measurement time** within 25 hours of issue. The receipts show it was retrieved later in this backfilled archive. Neither reconstruction represents a verified real-time forecast.

## Rerun from the model root

Use the original transport and regional configuration at bac46efdc plus this study folder and the accompanying delta_quality_paths_20261230 research scripts. The source receipts identify the versions used. WORK, BASE and SCRATCH denote separate new private directories. Use the November 19 archive and runtime from the earlier [heat and sediment study](../delta_heat_mud_20261230/plan.md). Set INPUTS to that study's forcing gauge database, THERMOMETERS to the separate November 19 original observation snapshot identified in thermometers-inputs.json, and MAP to the archived network geometry named by the digest in locations.json. The map only checks coordinates. The measured values are paired with the study's fixed channel IDs, never with a channel chosen by error.

```sh
PRIOR=tools/validation/delta_heat_mud_20261230
HERE=tools/validation/delta_temp_checks_20261230
python "$PRIOR/boundaries.py" "$INPUTS" "$BASE"
python "$PRIOR/water.py" "$ARCHIVE" "$WORK/network.pickle" > "$WORK/water.log"
cp "$HERE/channel_ids.json" "$WORK/channels.json"
python "$HERE/read_thermometers.py" "$THERMOMETERS" "$SCRATCH/obs.csv"
python "$HERE/locate.py" "$MAP"
for mode in original-held original-observed lake-held lake-observed
do
    python "$HERE/attribution.py" "$WORK" "$BASE" "$THERMOMETERS" "$SCRATCH" "$mode" > "$SCRATCH/$mode.json"
done
python "$HERE/diagnose.py" "$SCRATCH/original-held.npz" "$WORK/channels.json" "$SCRATCH/obs.csv"
python "$HERE/cross.py" "$SCRATCH" "$WORK/channels.json"
```

Read only the trusted hydraulic cache created by this invocation of water.py. The two observed-weather runs include later observations and must remain separate from the original issue files. The reconstruction preserves the incoming water temperature series and the temperature assumed for drainage even when the air series changes. All four runs use the first solved volumes for initialization and the original mass tolerance.

## Reading the results

The station summaries use measured quarters as weights for pooled root mean square error (RMSE). The mean of the six station RMSEs weights sites equally. Bias is model minus observation. The error decomposition uses the fraction of summed squared error accounted for by the mean error of each station and lead day. The diagnostic count of consecutive, opposite one-degree jumps inspects quarter-hour neighbors without removing readings. No instrument-specific calibration error was available.

The sensitivity numbers are the 2.5th, 50th and 97.5th percentiles of 5,000 draws of contiguous three-day blocks, with all sites observed on each sampled day kept together. Partial days and gaps are retained. The temperature report uses held-reading RMSE minus model RMSE. The weather contrasts use first case RMSE minus second case RMSE. Positive numbers favor the model or the second case. These spreads describe one weather trajectory, with fewer possible block placements at its edges. They are not confidence intervals over future forecasts.

The atmospheric inputs combine three airports and Rush Ranch. Exact coverage counts UTC quarters with at least one observation. The remaining quarters had a valid interpolation within the existing six-hour support limit. Individual station gaps are possible even when the blend has support. The cold bias and weather response cannot separate all possible causes, including boundary temperatures, station depth, radiation or vertical mixing.
