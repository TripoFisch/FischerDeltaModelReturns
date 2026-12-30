# New San Joaquin water and Delta drainage

The large October pulse is a **simulated water fraction**. Measured river inflow was unusually high among these seven starts. The Turner Cut discharge gauge disagreed with the model most strongly while the simulated pulse was growing. There is no identified thermometer before mixing at a modeled drainage outlet. No operating behavior changes here.

## What each experiment can establish

* [Return thermometers](returns.md) compares the [port inventory](ports.json) with the source configuration and the temperature series catalog. The catalog includes stations outside the Delta. It has source, site, variable and unit, but no authoritative link to a drain. A station name or nearby channel is insufficient. A zero measured volume means zero with a documented link in these inputs.
* [Flow and local water properties](pulse.md) matches [measurements](discharge.json) to unchanged five-minute water histories. The river discharge series at Vernalis is USGS 11303500 in cubic metres per second. **This is the configured river forcing site.** In six histories the supplied hydrograph follows later observations very closely. The source comparison cannot demonstrate forecast skill. The [Turner Cut archive](../delta_turner_maps_20261230/README.md) supplies separate CDEC measurements at inland gauges. Use first the file and receipt hashes, then the fixed PST conversion, quality flags, exact quarter hours, published signs and station positions already used there. Sample flow at the archived quarter, interpolated along the reach at the configured gauge chainage. Zero clock shifts. For holding, take the last admissible reference discharge in the 24 hours through issue. Missing rankable comparisons stay absent. Later receipt is allowed for these replays. Water temperature and specific conductance use Celsius and microsiemens per centimetre. A before or after window includes 96 quarter hours, with the crossing in the second window.
* [Water release time](cohorts.md) compares [full, early and measured-load tracers](cohorts.json). Early reports the marker from water introduced in the first 72 hours, including the last of those hours. Divide its value at the control peak by the control value to measure its contribution. Adjusted reports hypothetical marker concentration when the injected mass follows measured discharge. Its values are not water fractions. The five-minute water histories stay fixed. Missing or non-receiving quarters keep the original source. Marker mass is in cubic metres of unit concentration. Mean, peak and endpoint are volume-weighted channel concentrations. First and peak times count hours after issue. The total time over one percent can be discontinuous.
* [Thermal sensitivity](bounds.md) uses [direct heat runs](bounds.json) with the same archive, original restart, atmosphere and flow as the [earlier exchange study](../delta_heat_branches_20261230/README.md). Only positive drain inflows change, by five degrees either way within 0 to 40°C. Heat and volume receipts cover the full run. Compare measured quarters through the shorter common end. The optimistic error uses the closest value inside the three-simulation range independently at every observation. It cannot be used for prediction. Equal weights apply to present stations within a start and then to the seven starts. Counts refer to individual matched observations.
* [Direction at passage](direction.md) checks the [discharge sign](direction.json) where simulated marker exceeds one percent. Moving requires both magnitudes over five cubic metres per second. Opposed counts sign disagreements among those. Gross ratio is modeled divided by measured mean absolute discharge. The signed values called model and observed are weighted by the same simulated marker. Quarters without an independent matching gauge are excluded on both sides. We do not infer salt, temperature or material flux from this comparison. The rising sample is selected by the model and does not independently identify the arrival of river water.

The [summary](summary.json) retains each check. These are the same seven 2026 development starts on August 19, September 3 and 18, October 3 and 18, November 2 and 19. Shared support is 334 hours except the last case at 332 hours. They are historical simulations. Archived measurement timestamps do not establish data availability at issue. Source and downstream verification must be interpreted separately.

## Reproduce

Use Python 3.11 or newer with assertions on. Run `python -I tools/validation/delta_heat_returns_20261230/review_returns.py` to check the evidence and reconstruct the summary using only the Python standard library. This check does not recover the raw observations.

The private rerun needs the research source aa726678d and this folder, the environment and private W, X, NATIVE, REF archives of the [previous run](../delta_heat_branches_20261230/README.md) and the seven raw CDEC retrievals per station group under X/turner/web with their receipts. Set OUT to a new private directory. These commands use three workers. Do not publish solver arrays or measurement records.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_returns_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_branches_20261230:$V/delta_heat_origins_20261230:$V/delta_heat_upstream_20261230:$V/delta_heat_pulses_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT" "$OUT/pulse"
python "$H/tests.py"
python "$H/observations.py" "$W" "$X" "$REF" "$OUT"
python "$H/cohorts.py" "$W" "$X" "$REF" "$OUT/pulse"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
import sys,json
from pathlib import Path
from review_returns import DAYS,read
p=Path(sys.argv[1])
rows={d:read(p/"pulse"/(d+".json")) for d in DAYS}
(p/"cohorts.json").write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n")
PY
python "$H/direction.py" "$W" "$X" "$OUT/pulse" "$OUT"
python "$H/bounds.py" "$W" "$X" "$REF" "$OUT"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
import sys,json
from pathlib import Path
from review_returns import review
p=Path(sys.argv[1])
(p/"summary.json").write_text(json.dumps(review(p),indent=2,allow_nan=False)+"\n")
PY
for name in ports discharge cohorts direction bounds summary
do
    cmp "$OUT/$name.json" "$H/$name.json"
done
```
