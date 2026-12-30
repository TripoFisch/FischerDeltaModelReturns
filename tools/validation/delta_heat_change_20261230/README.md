# Delta air and water heat tests

Four registered studies share the [previous thermal restart and forecast inputs](../delta_heat_renewal_20261230/README.md). These are local experiments on the same seven development dates as the earlier work. They are historical replays using measurements retrieved later. They do not demonstrate that a forecast was publicly available or that an operational model improves. No protected dates enter any step.

## What is measured

Six CDEC thermometers cover the western and inland Delta. Keep unflagged water temperatures in °C at exact quarter hours with at least 48 valid forecast observations per measured station and start. Within each site and start take the root mean square of model errors. Average those errors over stations, then average the seven starts equally. The forecast lengths are 334 hours except 332 on November 19 when the water history ends. Terms such as second week refer to the available portion only.

The air exchange study scores 50,954 observations across all supported forecasts. Its holding comparison and all three subsequent studies use the same subset of 50,345 quarters from 39 combinations of station and start with a previous observation available by measurement time. Holding repeats the last reading within 25 hours. Archive retrieval times are later than issue. Unknown instrument uncertainty and the distinction between a point sample and the channel average limit interpretation of small changes.

## What changed

1. [Buoyancy protocol](plan.md) and [solver evidence](air.json). The original calculation is base, C corrects the initial thermal state, and CL adds the archived weather. The alternative calculation changes only the speed used in one of two turbulent exchange laws applied after issue. Positive B allows additional exchange, negative B reduces it. Both is the full proposed adjustment. Lift and stable isolate each part in separate complete model runs. They do not change wind forcing of water motion. The temperature solver includes these fluxes in its heat ledger.
2. [Pre-issue heating](changes.md) and [station results](changes.json). From here onward base is the previous CL channel simulation. The earlier [decaying offset](../delta_heat_renewal_20261230/contrast.md) is moving or M. The [partition forecast](../delta_heat_renewal_20261230/shares.md) is partition or P. Each estimate uses the same measured water history. A weight of one selects M, zero selects P. Average gives each half. Positive flux warms the water. The earlier [discount](../delta_temp_cycles_20261230/delta-temperature-agreement.md) reference used different initial conditions and is checked only for the full period.
3. [Projected demand](projection.md) and [station results](projection.json). Estimate surface demand for seven days at the previous 25-hour average water temperature. The residual correction adds the power per area needed for the past mean flux and equivalent depth to explain the observed warming trend. This residual includes transport, measurement error and missing physics. It does not identify any one source.
4. [Changing water temperature](column.md) and [station results](column.json). A second temperature calculation allows the reference water to warm and cool in response to forecast weather. It determines time-varying weights, without directly predicting a replacement channel temperature. Its new energy balance is checked independently of the main solver.

The last three studies estimate point temperatures. They do not alter downstream transport, the forecast heat budget or any other model layer. The coherence weight is one half minus half the ratio of the mean to the root mean square of signed daily heat input. It is a heuristic measure of consistent cooling, not a calibrated probability. All weather indicators use the existing empirical heat law to keep the two periods comparable. The solver continues to use a blend of two laws after issue.

## Reproduce the checks

From the repository root, run `python -I tools/validation/delta_heat_change_20261230/verify_public.py` with Python 3.11 or newer, assertions enabled. This standard library check imports the earlier controls and checks sample counts, paired station errors, summary means, weight calculations, energy tolerances and decision safeguards.

For the private replays use revision 7123a3440 plus this folder, the rebuilt native module at that revision, and the documented [previous research setup](../delta_heat_renewal_20261230/README.md) including its Python path. Set W, X, NATIVE and REF as in that setup. Restore the earlier results privately under X/heatrenewal. The X/tags, X/heatinfluence, X/heatflux, X/season/09-18, X/sky and X/sky_extra archives must also be present. Use a fresh directory for OUT, one thread per worker and trusted local caches only.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_change_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_renewal_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py" -v
python "$H/air_trial.py" "$W" "$X" "$REF" "$OUT"
python "$H/air_scores.py" "$X" "$REF" "$OUT"
for study in warming projection water_column
do
    python "$H/$study.py" "$W" "$X" "$REF" "$OUT"
done
for name in air changes projection column
do
    cmp "$H/$name.json" "$OUT/$name.json"
done
```

The three point studies share private arrays in OUT and run in that order. Raw weather, thermometer histories, model states and quarter-hour arrays remain private.
