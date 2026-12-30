# Direct origin tests for Delta heat

Use seven previous development dates in 2026, August 19, September 3 and 18, October 3 and 18, November 2 and 19. The common comparison ends 332 or 334 hours after each issue. The hydrodynamic histories are frozen. Keep the original direct forcing, restored thermal state, air forecast and channel assignments. The flow at the named Sacramento source determines which steps can receive an increment. Each replay uses only positive flow. All four conditions have the [same initial interpolation](clock.md).

## Separate evidence

- [Attribution](diagnosis.md) uses **later Freeport observations** to diagnose downstream errors. The [record](retrospective.json) and [summary](attribution-summary.json) never enter a forecast decision. Daily uses the earlier positive-volume mean change. Subdaily uses measured departures from the same reference wherever available within supported days. Both use the same increment on missing quarters of a supported day. Both leave all unsupported days unchanged. The thermal ledger reports signed and absolute added heat in joules. Opposite is the negative of the simulated difference for a direction check. It is not a separate simulation.
- [Discharge shares](shares.md) uses gauge timestamps only through issue. The actual archives were retrieved later, so this is still a retrospective replay. [Levels](levels.json), [changes over 24 hours](changes.json) and the [forecast decision](decision.json) use the earlier measurement support and no later Freeport observations to make predictions. Previous share calculations were selected for a full test after examining approximate results. No independent season is available.

The [protocol correction](registration.md) explains an initial error in the files linked from the two running records.

The [follow-up on time scales](windows.md) separates squared error in window means from variation around those means. The [window counts and components](windows.json) and [summary](windows-summary.json) retain differences in support from the main comparison. The units for these mean squares are °C². Use `python -I tools/validation/delta_heat_origins_20261230/review_intervals.py` to verify this separate question.

A separate [direction check](sign.md) uses the [squared residuals](sign.json) to determine whether scaling down the same measured-input response could help. Run `python -I tools/validation/delta_heat_origins_20261230/scaling.py` to recompute signs, fixed fraction controls and start omissions. This calculation uses no new observations.

## Reading the results

Base is the earlier corrected simulation using archived forecast weather. Pair is the earlier combined estimate for an individual station. In the attribution test add the simulated temperature change directly to each of those original estimates. This preserves the earlier [attribution](../delta_heat_pulses_20261230/attribution.md) convention. Shifted uses the approximate effect from repeatedly applying one day's pulse. Compare discrepancies with direct transport across the full matching clock. At Rio Vista, before ends just before the first temperature response above 0.01 per degree of input. Late starts with the earliest peak of that original pulse.

The [share calculation](../delta_heat_upstream_20261230/mix.md) uses the earlier contrast at each branch and changes only its contribution to the water arriving. The anchor updates the starting input without varying these shares. Both reproduce the earlier temperature increments from the measured histories and original path, speed and decay estimates. Fresh five-minute transport produces the solver results. Adding the resulting change to pair over a 25-hour handoff gives the estimates labeled exact. Anchor and share without a suffix use the one-day pulse approximation alone. Exact refers to replaying the model directly, not certainty about the river.

Temperature differences are in degrees Celsius. Compute each site's root mean square error on matching quarters, then average sites within a start and weight starts equally. For a site summary use only starts with valid observations at that site. The [earlier timing checks](../delta_heat_events_20261230/events.md) retain identical daily pairs. The [earlier upstream thresholds](../delta_heat_upstream_20261230/plan.md) remain in force. No source or solver default changes from either test.

## Reproduction

From the repository root use `python -I tools/validation/delta_heat_origins_20261230/review_origins.py` with Python 3.11 or newer and assertions enabled. It rechecks the published ledgers, requirements and scores, not unpublished time series.

For private reproduction use revision 7f179eaa2 with this folder, its native extension and the [preceding setup](../delta_heat_upstream_20261230/README.md), including its Python path, weather and frozen network archives. Restore X/heatpulses, X/heatevents and X/heatrenewal. NATIVE, W, X and REF keep their earlier meanings. OUT is an empty private folder.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_origins_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_upstream_20261230:$V/delta_heat_pulses_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py"
python "$H/origin.py" "$W" "$X" "$REF" "$OUT"
python "$H/check_cases.py" diagnosis "$X" "$REF" "$OUT"
python "$H/check_cases.py" forecast "$X" "$REF" "$OUT"
python "$H/intervals.py" "$X" "$REF" "$OUT"
python -I "$H/scaling.py" "$OUT"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
from review_origins import diagnose, forecasts
from review_intervals import summarize
from pathlib import Path
import json,sys
p=Path(sys.argv[1])
for name,reduce in (("attribution-summary",diagnose),("decision",forecasts),("windows-summary",summarize)):
    (p/(name+".json")).write_text(json.dumps(reduce(p),indent=2,allow_nan=False)+"\n")
PY
for name in retrospective attribution-summary levels changes decision windows windows-summary sign
do
    cmp "$OUT/$name.json" "$H/$name.json"
done
```
