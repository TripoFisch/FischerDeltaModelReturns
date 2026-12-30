# Turner Cut clocks and the October river pulse

The Turner current discrepancy survives the gauge audit. The large apparent **stage** discrepancy deserves separate treatment. Before November, Turner water levels appear about an hour early relative to other local levels and the station's own current records. We kept the archive untouched, including its timestamp labels and station signs. No clock change, solver or forecast was promoted.

## What was checked

* [Current and clock](clock.md) compares [reported signs](clock.json), flags and time fields. A rising quarter has a simulated Vernalis marker over one percent and a positive change from the previous quarter. Retreat includes steady marker values above the same threshold. Reported velocity and flow may share processing. Active means absolute flow over 5 m³/s and absolute speed over 0.01 m/s when checking the two sensors. For a comparison of two discharges both must exceed 5 m³/s in magnitude. Those are diagnostic exclusions, not instrument uncertainties.
* [Nearby stations](neighbours.md) gives [paired levels and flows](neighbours.json) at the exact Turner discharge times. Turner Cut (TRN), Holland Cut (HOL), Old River at Highway 4 (OH4), Old River at Bacon Island (OBI), Middle River (MDM) and Rough and Ready Island (RRI) have different coverage. A missing series cannot be counted as agreement. Use the native orientation of channel 172, from node 140 toward node 26. Discharges use linear interpolation between faces. The reference position is 1,571 feet. The independent pins on the [earlier map](../delta_turner_maps_20261230/README.md) are closer to 1,270 feet. Neither position establishes which side of the island carries the flow.
* [Heat](thermal.md) gives [paired thermal errors](thermal.json) in degrees Celsius. It compares the direct channel result and the earlier combined estimate against the same readings. The separate Vernalis attribution uses later measurements only to diagnose temperature sensitivity. For each nonoverlapping 25-hour block with at least 75 valid quarters, total squared error equals the sum of squared deviations from the mean error plus sample count times squared mean error. The common-block test needs eight valid temperatures in each direction-agreement group. Simulated tracer growth defines the comparison, so association does not establish causality.
* [Offset](offset.md) gives [relative timing](offset.json). At each station subtract the mean and project on a fixed 745-minute tide. Positive minutes denote later arrival. Wrap differences to within half a tide. Use the median of the five neighboring stage phases separately for measurements and model output. Compare the medians of five August to October histories and two November histories. Contrast sensitivities use identical available quarters. Earlier means reading the value labeled one hour earlier at the comparison time. No wraparound is allowed. A small error alone cannot identify the correct clock.
* [Rating](rating.md) checks [instrument agreement](rating.json) independently of any simulated water. For measured stage z, velocity v and training mean stage m, the four predictors in fit.full are 1, v, z−m and v(z−m). The resulting discharge sensitivity to velocity is an effective area. Its dependence on stage is the last coefficient. Train only on the two November records, or the other November record in a November comparison. Evaluate alternative clock labels on the same times. The study is retrospective and cannot prove an absolute time offset.
* [Changing stage difference](contrast.md) compares [nominal and conditional times](contrast.json) on identical support. Only the five earlier Turner level records have a diagnostic alternative, using the value labeled one hour before each fixed comparison. Other stations and all discharges retain their original times. Remove the average difference on the paired record before comparing stages. The stores cover different points on a river. Without an established common datum, these are not hydraulic heads across a branch. The [summary](summary.json) retains all outcomes.

## Source limits

The [station metadata receipts](../delta_turner_maps_20261230/map.json) identify archived CDEC and USGS listings. The CDEC site history reports a flow operator transition to USBR on December 9, 2025. Sensors 1, 20 and 21 list DATA XCHG-FLOWWEST. The USGS listing identifies PST and gives no vertical datum. Neither listing independently establishes the instrument clock for each 2026 series. Both CDEC date fields agree on these samples, which only checks consistency within the feed.

We use CDEC fixed UTC minus eight hours in the reference. Sensor 1 is in feet, 20 in cubic feet per second, and 21 in feet per second. Screen flags, sentinel values, units and off-clock samples before conversion to SI. Unshifted five-minute flows are sampled at the end of each quarter. Timing variants include the preceding three five-minute values through the endpoint, a centered three-value mean and separate quarter-hour or hourly displacements. These are sensitivity checks, never candidate offsets selected for fit.

The seven already open histories begin August 19, September 3 and 18, October 3 and 18, November 2 and 19, 2026. The shared clock covers 334 hours on the first six and 332 hours on the last. No period observes the clock change itself. The archived water uses historical forcing, including Vernalis discharges closely matching later observations. The comparisons do not demonstrate skill at time of issue.

## Reproduction

Run `python -I tools/validation/delta_turner_gauge_20261230/review_gauge.py` from the repository with Python 3.11 or newer and assertions enabled to check the retained comparisons with the standard library. It does not need private observations.

Private reproduction uses the research source 9cc82fe43 plus this folder and the W, X, NATIVE, REF and Python environment of the [earlier release-time study](../delta_heat_returns_20261230/README.md). Restore the original X/turner archives and hydraulic arrays with the [map study](../delta_turner_maps_20261230/README.md). Use the earlier private heatreturns/pulse, heatbranches, heatrenewal and heatevents arrays under X. Keep the authoritative archives read-only. Set OUT to an unused private directory.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_turner_gauge_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_returns_20261230:$V/delta_heat_branches_20261230:$V/delta_heat_origins_20261230:$V/delta_heat_upstream_20261230:$V/delta_heat_pulses_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py"
for run in timing levels thermal offset rating stage_sensitivity
do
    python "$H/$run.py" "$W" "$X" "$REF" "$OUT"
done
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
import sys,json
from pathlib import Path
from review_gauge import review
p=Path(sys.argv[1])
(p/"summary.json").write_text(json.dumps(review(p),indent=2,allow_nan=False)+"\n")
PY
for f in clock neighbours thermal offset rating contrast summary
do
    cmp "$OUT/$f.json" "$H/$f.json"
done
```
