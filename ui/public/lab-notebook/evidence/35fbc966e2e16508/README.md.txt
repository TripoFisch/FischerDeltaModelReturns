# Sacramento River inflow and water temperature

These development tests use the same seven 2026 starts as the [earlier thermal event comparison](../delta_heat_events_20261230/README.md). The forecast interval stops at the common end of the weather and water records, 332 or 334 hours after issue. Six sites are represented by simulated channel means. Temperature and error are in degrees Celsius. For site comparisons compute root mean square error over paired observations at each site, average sites within each start and weight starts equally. The previous comparison describes the measurement criteria and the event rules.

## Three independent questions

* [Transport sensitivity](plan.md) releases only through the positive, named Sacramento inflow. The original source is replaced with a new array so no other port can change via shared values. For a one-degree input the central temperature response is half the difference between the warm and cold simulations. The midpoint departure is half their sum minus the control. The dye experiment has zero initial concentration. It measures the surviving fraction of input water in each channel, without air exchange. The [responses](pulses.json) give the first value above 0.01, earliest peak and first time when half the accumulated positive response arrived, in hours after issue. Undetectable signals have no reported times. The heat field in joules is the magnitude of the positive increment. The cold increment has equal magnitude and opposite sign.
* [Upstream forecasts](river.md) compare changes in the temperature at Freeport to the unchanged input and the last measurement. The receiving-volume weights and measurements are from the [earlier source analysis](../delta_heat_flux_20261230/imports.md). All forecasts use only values with timestamps through issue, plus archived forecast weather. The measurement archive itself was retrieved later. Publication time is unverified. Neither this exercise nor the controls are prospective. The [level comparison](forecast.json), [event comparison](events.json) and [criteria](decisions.json) retain every start. Two October issues had too few complete earlier days. The water temperature input stayed unchanged on those dates. The approximate transport agreement on those cases is automatic and provides no evidence.
* [Upstream attribution](attribution.md) uses measured values after issue. It is isolated from every prediction and is only a diagnostic of the existing residuals. The [summary](attribution.json) retains every day's coverage and every supported period. The model's response to the first day cannot be assumed to apply perfectly to later days, particularly when flow reverses. Future observations are unavailable to actual forecasts.

## Reading the labels

The original weather-driven simulation is base or CL. Its corrected site estimate is pair, the earlier combined point forecast. Solver changes the Freeport input and replays all channels. Direct adds the difference between solver and CL to pair, with a 25-hour linear handoff. River approximates direct by reusing the first day's response for each later forecast day. Trend and weather are analogous approximations using only the preceding daily temperature slope or the change in daily surface heating. All source comparisons retain the same constant reference. Only the named inflow is changed by the transport experiments. The forecast never adds fourteen daily temperature increments together.

Small numerical differences in station scores are descriptive. Water surface flux, vertical and cross-channel gradients, gauge errors and operational changes are unresolved. No independent seasonal test, release or change to operational physics is implied.

## Reproduction

Run `python -I tools/validation/delta_heat_pulses_20261230/review_scores.py` from the repository root with Python 3.11 or newer and assertions enabled. Public verification recomputes the decisions and checks arithmetic against previous receipts. It cannot reconstruct raw traces.

For the full test, restore the [earlier protocol and environment](../delta_heat_events_20261230/README.md) on dd07eb2f8 with this folder, including X/heatevents, X/heatrenewal and the other private archives. W, X, REF and NATIVE are as in that recipe. OUT is a new private folder. Add the earlier source folder to the import path. Run from the repository root.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_pulses_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_events_20261230:$V/delta_heat_flux_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py"
python "$H/pulse.py" "$W" "$X" "$REF" "$OUT"
python "$H/report.py" pulses "$X" "$REF" "$OUT"
python "$H/freeport.py" inputs "$W" "$X" "$REF" "$OUT"
python "$H/freeport.py" solver "$W" "$X" "$REF" "$OUT"
python "$H/report.py" forecast "$X" "$REF" "$OUT"
python "$H/attribution.py" "$W" "$X" "$REF" "$OUT"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
from review_scores import decisions
from pathlib import Path
import sys, json
p=Path(sys.argv[1])
(p/"decisions.json").write_text(json.dumps(decisions(p),indent=2,allow_nan=False)+"\n")
PY
for name in pulses forecast events attribution decisions
do
    cmp "$H/$name.json" "$OUT/$name.json"
done
```
