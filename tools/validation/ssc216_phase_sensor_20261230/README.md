# Can a local instrument predict the tide's effect on suspended sediment?

The four linked studies ask whether a tide-shaped estimate at a sensor improves on keeping its latest reading or its recent median. [Phase](protocol.md) fits three distinct pairs of hydraulic features. [Latency](latency.md) diagnoses a sample-count failure in the fixed clock. [Range](support.md) separates choosing the local level from forecasting a change. [Cycle](cycle.md) checks whether the previous tide supplied repeatable evidence. Each follow-up uses the same three development periods. Subsequent hypotheses use failures seen in earlier tests and need a separate future test.

The output is an optical equivalent of suspended sediment in mg/L for a station. It does not enter the channel or add to the mass budget. The imported [anchor calculation](../ssc216_signal_20261230/anchor.py) supplies the same time windows, observation support and conversion stresses. The only earlier measurements available here by construction occur in the 100 quarters ending at issue. Delays of 0, 2 and 6 hours withhold the last 0, 8 and 24 quarters. The delayed experiments retain the preceding clock and shorten the usable history. The earlier samples do not certify on-time operational receipt. Flow coordinates come from frozen water replays with retrospective forcing limitations. Only past sensor values enter prediction. Projected hydraulics can affect a physical refusal if the fitted concentration would become nonpositive. Replacing future verification data cannot affect the fit. The historical two-way split is a repeatability check between earlier blocks, not a forward forecast.

The overlap supports 13 station-start comparisons at five stations across 18 October, 2 November and 19 November 2026. Each station receives equal weight after averaging its supported starts. The first two have 336 hours of possible support, the last 332. No measured peak is removed from the main score. Removing the highest training value in the cycle study affects an admission check only. The earlier sample can still be used in the final regression. Calibration multipliers from older sample pairs represent uncertainty and include spatial and timing differences. No estimate is a direct bottle measurement. A like-for-like DSM2 sediment forecast is unavailable.

## Offline reproduction

Start with the trusted study inputs described in the [record of physical replays](../ssc216_memory_20261230/README.md). Reproduce the original model into a private MODEL directory and set W, OBS and OUT as instructed there. Use the matching Python and native solver environment. Never open untrusted pickle files. The verification scripts only read trusted model inputs. Files in OUT are disposable comparisons. Each follow-up also asserts control equality against earlier stored tables.

~~~sh
V=tools/validation
D=$V/ssc216_phase_sensor_20261230
export PYTHONPATH="$D:$V/ssc216_signal_20261230:$V/ssc216_memory_20261230:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$D/check_latency.py" "$D/check_cycle.py"
python -B "$D/predict.py" "$W" "$MODEL" "$OBS" "$OUT/results.json"
python -B "$D/latency.py" "$W" "$MODEL" "$OBS" "$OUT/latency.json"
python -B "$D/range_compare.py" "$W" "$MODEL" "$OBS" "$OUT/support.json"
python -B "$D/cycle.py" "$W" "$MODEL" "$OBS" "$OUT/cycle.json"
for key in results latency support cycle
do
    cmp "$D/$key.json" "$OUT/$key.json"
done
~~~

A forecast with zero active periods is exactly its fallback. Treat any reductions confined to a few placements and timing scenarios as diagnostics only.
