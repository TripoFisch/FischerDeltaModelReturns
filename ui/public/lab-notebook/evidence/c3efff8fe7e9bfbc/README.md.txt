# Upstream heat on the Sacramento River

These are retrospective tests on seven previously open 2026 starts. They begin on August 19, September 3 and 18, October 3 and 18 and November 2 and 19. They end at the common weather and water horizon of 332 or 334 hours. Thermal inputs use the seven days ending at issue and the archived forecast weather. Observation timestamps satisfy the cutoff. The archive was retrieved later, so issued performance remains unverified. No forecast or source default changed.

## Four questions

* The [tributary plan](plan.md) and [input comparisons](supply.json) test delayed changes at Wilkins Slough, Gridley and Fair Oaks. Path lengths come from the mapped river, Feather and American reaches in the [region](../../../regions/sf-bay-delta/region.toml). The Feather connection uses the downstream join on the Sacramento mapped for the Oroville and Yuba flow paths. The Freeport endpoint is the USGS gauge chainage. The target observations remain CDEC Freeport.
* The [transport plan](travel.md) carries the fixed-share prediction through the earlier solver. In [levels](levels.json) and [daily changes](changes.json), solver and direct are the full rerun and its effect on the existing station forecast. Base and pair are the matching originals. Branch uses the earlier daily pulse responses to estimate direct. Join shortens upstream paths by 23.43 km using the regional river geometry. The separate tidal grid gives roughly 19 km. Geometry is a sensitivity test. Measurement clocks never change.
* The [mixing test](mix.md) uses [daily mixtures](mix.json) and a second full replay. Mixed, mix_solver and mix_direct play the same roles as branch, solver and direct. Share varies only the fractions. Fade relaxes changes over the corresponding travel time after earlier observed parcels run out. Fixed_fade applies this rule to the first calculation.
* The [neighbor check](neighbors.md) compares [observed earlier changes](neighbors.json) in simultaneous and travel-aligned daily means. For parcel alignment the older endpoints are the different nominal travel times before issue. The newer endpoints are those times minus the smallest of them. This compares the same interval length at each station without looking forward.

## Methods and limits

The anchor is the recent daily mean at Freeport if available. Branch fractions use hourly means of positive-part discharge, averaged over the previous week. Estimated travel uses regional paths divided by the trial speed. For a branch taking fewer hours than forecast lead, the latest earlier temperature is held. Net surface heat flux is linearized around the anchor using a centered 0.1°C perturbation. For each travel interval the temperature contrast shrinks exponentially with this heat coefficient divided by water heat capacity per unit area. Path also adds the change in integrated surface heating along the route. Atmos uses that change alone. These uniform-depth and regional-weather estimates do not resolve reservoir operations or later lateral inflows.

Freeport errors weight the squared difference by positive receiving volume, then take a square root, then average starts. For downstream sites use the [earlier pulse comparisons](../delta_heat_pulses_20261230/README.md) and [event tests](../delta_heat_events_20261230/README.md). The [decisions](decisions.json) check all starts and omissions. The physical flag here is a solver error screen. It does not establish hydraulic validity. The shifted-pulse method cannot be trusted on strong or persistent changes without checking a direct replay. A small average gain in such an approximation is not a promotion result.

## Reproduction

Public checks require Python 3.11 or newer and assertions enabled. Run `python -I tools/validation/delta_heat_upstream_20261230/review_upstream.py`. This checks published reductions, criteria and map hashes without recovering private readings.

For a private replay use 9b0e5934f with this folder and the [preceding environment and archives](../delta_heat_pulses_20261230/README.md). Restore that experiment in X/heatpulses and retain its Python path, including the source studies. NATIVE is the rebuilt extension. OUT is a fresh private folder.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_upstream_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_pulses_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py"
for step in mixture simulate changing
do
    python "$H/$step.py" "$W" "$X" "$REF" "$OUT"
done
python "$H/routed.py" "$X" "$REF" "$OUT"
python "$H/neighbors.py" "$REF" "$OUT"
PYTHONPATH="$H:$PYTHONPATH" python - "$OUT" <<'PY'
from review_upstream import decisions
from pathlib import Path
import json,sys
p=Path(sys.argv[1])
(p/"decisions.json").write_text(json.dumps(decisions(p),indent=2,allow_nan=False)+"\n")
PY
for name in supply mix levels changes neighbors decisions
do
    cmp "$OUT/$name.json" "$H/$name.json"
done
```
