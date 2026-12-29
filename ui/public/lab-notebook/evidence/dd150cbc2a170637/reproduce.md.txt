# Reproducing the slough and sensor experiments

Use a disposable checkout at v2.1.3 (d4fb95abab589f11f09d7b3989f2552fe0bf83df) with the earlier local studies and this directory. The [receipts](receipts.json) bind the experiments to their dependencies and the previous notebook. Each plan records the control, stopping conditions and issue-time rules. The [results](README.md) distinguish replays, physical checks and operational use. Scripts write into this directory. Use an isolated process for each command because the dated studies use short Python import names.

Follow the [previous instructions](../bay_tidal_reach_20261228/reproduce.md) for Python, the matching native build and terrain archives. Set ROOT to the checkout, RESEARCH to private scratch and POOL to the parent of the two frozen packages. The compiled extension and test dependencies must already be available. Define the search order as follows.

```sh
export VAL="$ROOT/tools/validation"
export FORK="$VAL/bay_fork_pressure_20261228"
export SHAPE="$VAL/bay_channel_shapes_20261228"
export TIDAL="$VAL/bay_tidal_flux_20261228"
export FR="$VAL/bay_franks_20261228"
export WD="$VAL/bay_west_delta_20261228"
export TR="$VAL/bay_tidal_reach_20261228"
export SS="$VAL/bay_slough_physics_20261228"
export PYTHONPATH="$SS:$TR:$WD:$FR:$VAL/bay_exchange_20261228:$FORK:$SHAPE:$TIDAL:$ROOT/python:$PYTHONPATH:$VAL"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
export RESEARCH
cd "$SS"
```

## Rebuild the comparisons from saved series

These checks require the earlier observation files and control arrays. Only the raw QUAL recheck needs the private 53-file package, whose absolute location in qual.py is the original archive root. The deployment files, production server, protected reserve and external services are unnecessary.

```sh
python -B score_slough.py threemile path bend constriction
python -B score_slough.py liberty direct connected travel
python -B score_slough.py residence remote near pulse
python -B score_slough.py pin positions
python -B depth_score.py
python -B slough_exchange.py
python -B gauge_stress.py
python -B qual.py
python -B tables.py
python -B -m pytest -q -p no:cacheprovider test_slough.py
```

The new QUAL scores use the quarter-hour traces in [the archived comparison](../salinity_matched_reference/README.md). Compare the station and timestamp masks directly. Do not compare against its published errors of daily means. A modified archive or divergent readings should fail the check. The public paired tables remain readable without private inputs.

## Rebuild the water and tracer series

Use the original frozen-20261204 and nov19-frozen directories. On another guest update the absolute package path in screen.py and qual.py and preserve the original path when resolving the historical declaration. Use the [Franks procedure](../bay_franks_20261228/reproduce.md) to generate the six private caches. Never read pickled states from another source. Verify the pinned DWR 10 m Delta terrain and the matching map extract in RESEARCH/input. The earlier four public flow histories are frozen with their checksums. Pressure or flow series from an adjacent station are not interchangeable with Liberty Island flow.

```sh
python -B -c 'import group_limiter,os;group_limiter.prepare(os.environ["ROOT"]+"/python",os.environ["RESEARCH"]+"/build/grouped")'
python -B survey_reach.py "$POOL/frozen-20261204"
python -B screen.py
python -B -c 'import sensor;sensor.locations()'
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    pkg="$POOL/frozen-20261204"
    if [ "$c" = nov19 ]; then pkg="$POOL/nov19-frozen"; fi
    cd "$RESEARCH/hypothesis/$c"
    python -B "$SS/trial_water.py" "$pkg" "$c" path bend constriction direct connected travel
    PYTHONPATH="$RESEARCH/build/grouped:$PYTHONPATH" python -B "$SS/sensor.py" "$pkg" "$c" positions partition memory
    python -B "$SS/pocket.py" "$c"
done
cd "$SS"
```

Give each hydraulic job its own scratch directory. The temporary cold cache stores only the common transfer before expanded hydraulics. Keep it private, run the arms in order and remove it with that scratch directory. Each dated output includes the water and salt checks. Only the instrument experiment uses the copied transport library with shared parent ports. The blank partition must reproduce the original control to 1e-5. After recomputation run the comparison commands above. Compare arrays and clock masks before byte hashes when using different compression or numerical libraries.

The model normalizes conductivity to 25 °C. Relative RMSE changes use the same measured times in both series. A station interval with fewer than 24 valid readings is ineligible. Hold comparisons require a known prior reading. No missing reading is converted to zero. Repeated station runs and overlapping lead bands are correlated. A sign count is descriptive.

