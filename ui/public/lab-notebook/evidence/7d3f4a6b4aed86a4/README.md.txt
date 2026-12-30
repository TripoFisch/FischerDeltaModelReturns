# Heat arriving from different parts of the Delta

These tests use the seven already open development starts of 2026. Their issue dates are August 19, September 3 and 18, October 3 and 18, November 2 and 19. Compare common support through 332 or 334 hours. Retain the same observed station times, stored water histories, thermal initialization and archived forecast atmosphere as in the [previous attribution](../delta_heat_origins_20261230/README.md). No operational inputs or defaults changed.

## Three questions

* [Two rivers](rivers.md) uses post-issue observations for diagnosis. It reuses the Sacramento-only replay and directly runs Vernalis alone and both rivers. The [runs](rivers.json) and [summary](rivers-summary.json) are **not forecasts**. The quarter-hour control comparison checks the actual thermometer times as before. Only the added heat estimate uses the proxy that one hourly reading represents the preceding hour. Half-hourly interpolation is never counted as an observation. The two cases leave all other ports alone. Changes apply only to receiving water, retaining [the original first-step interpolation](../delta_heat_origins_20261230/clock.md).
* [Exchange](exchange.md) tests two independent influences and their combination. The [levels](levels.json), [24-hour changes](changes.json) and [checks](decision.json) use archived weather and earlier input estimates. No later river measurements are used in these calculations. As in the previous tests, the underlying gauge archive was obtained later. Observation timestamps are suitable for a replay but availability at issue is unverified. Earlier water, even for forecasts beginning later in the archive, is never updated with later measurements.
* [Delivery](delivery.md) measures only transport. The [runs](delivery.json) and [summary](delivery-summary.json) release a unit marker into one group of positive inflows through the end of each comparison. Numbers are fractions of modeled channel water, not temperatures. An absent signal says nothing about water that arrived before issue. A site reports a detection only if more than one percent of the water in that channel carries the marker.

## Definitions

The unchanged simulation is base. Pair is the [previous combined station estimate](../delta_heat_events_20261230/README.md). For retrospective diagnosis use the direct change in either earlier series. For station predictions add the simulated change to pair with a 25-hour handoff. In levels, names ending in solver denote direct simulated channel means. Store, banks and combined without this suffix are the corresponding corrected station estimates. Compute root mean square error in degrees Celsius at each site on paired observations, average available sites at each start and then average starts equally. Report all date omissions and earlier hold and event safeguards. In both factorial comparisons the interaction is the difference between the joint change and the sum of the individual changes. It is calculated at all supported quarter hours, without filling any missing observations.

Store uses the mean temperature of the five freshwater inputs with a one-day relaxation and half-metre mixed depth. The extra heat entering the network relative to the earlier drain input is delta_J. The storage ledger itself is per unit area. No baseline return volume or site-specific mixing coefficient is adjusted. Banks uses the crossed-string open-sky fraction of a long rectangular section. For width W and height H this is W divided by the sum of H and the hypotenuse. It replaces the blocked fraction of incoming radiation with long-wave emission from idealized banks at air temperature. The sky and change_W_m2 fields summarize the surface-area-weighted sky fraction and the corresponding incoming power change over the post-issue solver clock. The measured temperatures are evaluated only on the shared shorter clock. Real direct shading and bank temperatures need independent measurements. Neither hypothesis claims surveyed geometries or measured drainage temperatures.

## Reproduction

Run `python -I tools/validation/delta_heat_branches_20261230/review_branches.py` in the repository with Python 3.11 or later and assertions enabled. This checks the shared ledgers and reconstructs decisions and aggregate comparisons. It does not reproduce the underlying time series.

For full private reproduction use 10ab87101 with this folder, a matching native extension and the [earlier environment](../delta_heat_origins_20261230/README.md), including its Python path. Restore X/heatorigins and upstream archives. W, X, NATIVE and REF keep their meanings from the earlier instructions. Use a fresh folder OUT.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_branches_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_origins_20261230:$V/delta_heat_upstream_20261230:$V/delta_heat_pulses_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT" "$OUT/marks"
python "$H/tests.py"
python "$H/branches.py" "$W" "$X" "$REF" "$OUT"
python "$H/local_exchange.py" "$W" "$X" "$REF" "$OUT"
python "$H/paired.py" rivers "$X" "$REF" "$OUT"
python "$H/paired.py" exchange "$X" "$REF" "$OUT"
python "$H/delivery.py" "$W" "$X" "$OUT/marks"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
from review_branches import diagnostic,forecasts,delivery,read
from pathlib import Path
import json,sys
p=Path(sys.argv[1])
sources=read(p/"rivers.json")
marker={k:{d:read(p/"marks"/(d+"-"+k+".json")) for d in sources} for k in ("sjr","drainage")}
(p/"delivery.json").write_text(json.dumps(marker,indent=2,allow_nan=False)+"\n")
for name,func in (("rivers-summary",diagnostic),("decision",forecasts),("delivery-summary",delivery)):
    (p/(name+".json")).write_text(json.dumps(func(p),indent=2,allow_nan=False)+"\n")
PY
for name in rivers rivers-summary levels changes decision delivery delivery-summary
do
    cmp "$OUT/$name.json" "$H/$name.json"
done
```
