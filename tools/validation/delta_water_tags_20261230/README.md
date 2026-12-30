# Water origin, heat and drainage in seven Delta replays

These are controlled tests on the same water used in the [archived weather comparison](../delta_sky_heat_20261230/README.md). No intervention affects hydrodynamics. No changes are made to production defaults. The seven dates are development diagnostics. Some inputs were retrieved later. These are not issued forecasts.

## What the instruments can check

The [water and heat test](delta-water-tags.md) follows a dimensionless dye and two temperature perturbations. They are theoretical markers carried by the solver. The displayed fractions are channel means weighted by water volume. Each label starts at one or enters at one. The effects of surface exchange, transport and mixing act on the heat pulse. Each temperature sensitivity is half the channel difference between the hot and cold perturbations. The midpoint departure measures asymmetry, including effects of the numerical limiter. One remaining degree per degree added is complete thermal memory.

The [closure test](delta-tag-closure.md) checks a numerical limitation of independent labels against a constant tracer on identical flows. The per-label global budgets and the agreement of local fractions with unity are separate checks. A label can conserve total mass even when the individual fractions differ from a joint mixture. Outputs retain the original solver values without renormalization.

The [crossed forcing test](delta-heat-switch.md) uses real temperature observations only after the four water runs are complete. The two ways of transporting a weather signal are the surface heat calculation and inflowing water assigned the drainage temperature. Air-only leaves drainage inputs unchanged. Drains-only keeps the control surface calculation. Each reported contribution averages the two possible switching orders. The raw interaction is the full change minus the two single changes, before the interaction is shared. The contributions explain modeled temperature changes, not a change in the heat inventory. Only paired station scores can show whether accuracy improved.

## Reproduce

Follow the [weather study](../delta_sky_heat_20261230/README.md) and the [travel study](../delta_travel_heat_20261230/plan.md) first. Restore the six original cases under W, plus the trusted September 18 case in ARCHIVE/season/09-18. ARCHIVE/sky/driver.json and ARCHIVE/sky_extra/driver.json are the two corresponding private single-cycle weather files. REF is the frozen read-only observation database. Use only locally generated trusted caches. Control hashes establish provenance within this workflow but cannot make an arbitrary cache safe to open.

Run at the repository root with the project Python environment, native solver and assertions enabled. Keep temporary arrays in a new private OUT directory. Never commit the water histories, raw forecasts, raw instrument readings or temporary arrays.

```sh
set -eu
V="$PWD/tools/validation"
Y="$V/delta_water_tags_20261230"
export PYTHONPATH="$PWD/python:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$OUT/tags" "$OUT/switch"
for d in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python "$Y/trace_heat.py" "$d" "$W" "$ARCHIVE/season/09-18" "$OUT/tags"
    python "$Y/switch.py" "$d" "$W" "$ARCHIVE" "$OUT/switch"
done
python "$Y/summarize.py" "$OUT/tags" > "$OUT/water.json"
python "$Y/closure.py" "$W" "$ARCHIVE/season/09-18" "$OUT/tags" "$OUT/closure.json"
python "$Y/cross.py" "$OUT/switch" "$REF" > "$OUT/paths.json"
python "$Y/audit.py" "$OUT"
```

The scored period extends to hour 334 except on November 19, when the water solver ends at hour 332. Closure checks use all simulated times, including the unscored tail. All temperature errors are in degrees Celsius. Compare versions only over identical timestamps. Use the common rows for persistence.
