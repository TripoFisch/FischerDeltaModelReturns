# Travel time, solar heating and Delta temperature events

These experiments test point forecasts using six thermometers from the [earlier heat study](../delta_heat_change_20261230/README.md). All seven starts were already open for development. The starts in 2026 were August 19, September 3 and 18, October 3 and 18, and November 2 and 19. No independent season was available. The station archive was retrieved after the issues. These are retrospective estimates and no operational default changed.

## Evidence

| Study | Main question | Evidence |
| --- | --- | --- |
| [Daylight exposure](daylight.md) | Does transport change the sunlight reaching the measured water? | [Point errors and exposure ledgers](daylight.json) |
| [Event timing](events.md) | Were the strongest warming and cooling days captured? | [Station and start checks](events.json) |
| [Timing spread](smoothing.md) | Does a wider range of arrivals smooth the temperature change? | [Point errors](spread.json) and [event errors](spread-events.json) |
| [Combined estimates](combined.md) | Do changes to light exposure and arrival times reinforce each other? | [Point errors](combined.json), [event errors](combined-events.json) and [decisions](decisions.json) |

Temperature error is in °C. Use all 50,345 common quarter-hour temperatures from 39 site and date combinations on the frozen observation clock. Calculate root mean square error at each site in each period. Average sites within a start, then average the dates equally. The comparison covers 334 hours except 332 on November 19. The final day is always partial. Use only the 46,089 exact observed pairs 24 hours apart for changes. A full day of change needs at least 80 pairs to qualify for the strongest-event test. Preserve missing intervals. A point sample can differ from a cross-sectional mean even with a perfect thermometer. Instrument uncertainty is unknown.

In each score file base is the unchanged simulation with corrected initial water and archived weather. In event files fallback is the earlier calculation without either change. Hold repeats the last measured temperature. The other controls and their receipt limitations are defined in the [projection experiment](../delta_heat_change_20261230/projection.md). Residual is its heat-balance estimate. It combines the previous decaying offset and a split between local and incoming water using surface energy at a fixed measured temperature and the estimated remainder of the earlier budget.

## What the labels measure

The four markers in daylight.py start at zero. Incoming water and storage contain no marker at issue. Water reaching storage can retain but cannot acquire a new signal there. Source updates follow each five-minute transport step. The two light markers are in joules per cubic metre, the unit power exposure in seconds per metre and the channel clock in seconds. The marker budgets integrate these over volume. The clock measures a volume-weighted modelled time exposed in channels since issue. It is capped by the observed simulation window conceptually and does not include time before issue. No individual parcel age is measured. Multiplying unit power exposure by the local mean depth gives the exposure time in an equivalent column. A path through shallower water can yield more equivalent hours than have elapsed.

Phase divides transported sunlight minus a transported daily mean by the unit power exposure. Cumulative uses the stationary mean over the elapsed period as the reference. Section uses local depth divided by time in channels to express the dose difference as power per area. These are alternative estimates of an influence on forecast weights. They do not inject energy into the main solver. Independent limiting of the four marker fields can affect local ratios even when each global budget closes.

Spread and entire use the channel clock at seven days for the standard deviation of an idealized exponential timing distribution. Daily uses 24 hours. The filters operate on forecasts already available at issue and do not change a station clock. They cannot be interpreted as causal transport kernels. The combined estimates pair, unit and wide apply daily to section, daily to phase and spread to section, respectively.

For event timing the best fast shift is a diagnostic integer-hour offset, with positive values sampling a later model value. A positive event lag means the strongest predicted day comes later than the strongest measured day. Neither changes the forecast or the official comparison. The sign count tests the predicted change on the observed event day. Predicting a change of zero is never credited as a sign match.

## Checks

From the repository root with Python 3.11 or newer and assertions enabled, run `python -I tools/validation/delta_heat_events_20261230/check_public.py`. The script uses the standard library and public evidence to check control scores, exposure formulas, event reductions, individual station omissions and decision safeguards. It cannot reconstruct raw measurements.

Private reproduction requires revision 323b6b93f with this folder, the native solver rebuilt at that revision and the [previous research environment](../delta_heat_change_20261230/README.md) including its Python path. Restore its private output in X/heatchange, the preceding point controls in X/heatrenewal and the other water and weather archives from those instructions. W is the original six-case archive, X the private study root, REF the read-only frozen observation archive and OUT a new private folder. Use trusted inputs only.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_events_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_change_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py"
python "$H/daylight.py" "$W" "$X" "$OUT"
for step in daylight_scores events spread
do
    python "$H/$step.py" "$X" "$REF" "$OUT"
done
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
from check_public import decisions
from pathlib import Path
import sys, json
p = Path(sys.argv[1])
(p / "decisions.json").write_text(json.dumps(decisions(p), indent=2, allow_nan=False) + "\n")
PY
for name in daylight events spread spread-events combined combined-events decisions
do
    cmp "$OUT/$name.json" "$H/$name.json"
done
```
