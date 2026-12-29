# Two independent tests of transport time

## Rotation at the junction

After [the Lyon steps](confluences.md), run `python -B travel_age.py n method` for n of 12 and 24, each with half and combined. Then run `python -B travel_age.py review`. Age means time since first contact, measured as the section distance divided by a positive speed. The normalized speeds have mean one and are sampled at equal-area quantiles. The scalar is combined using their flow weights, giving a unit mean reciprocal speed after weighting. This step is a representation of unresolved age variability. Individual streamlines do not feed energy back into a new circulation. Gains, logger exclusions and directions apply to full blocks. The six forecast arms and five controls in age-robust.csv share their respective meter support. Gains are coded with P for plus 5% and M for minus 5%, in sorted probe order. If a logger was already missing, the relevant choices are redundant. The 46 stresses are correlated, never 46 new campaigns.

## Penetration of salt upriver

Begin after [the tidal comparisons](tidal-mechanisms.md) in a fresh disposable copy. Leave the observed intrusion limits and rejected dry mouths intact. The 250 m grid is split into cases 1–12, 13–19 and 20–32. Retain the 500 m control at 1–32. The long runs reproduce the corresponding first 160 cycles to within one millionth of a metre where they finish. Run with the prior study's environment, shared objects and frozen source tables.

```sh
g++ -O3 -std=c++17 -fPIC -shared finite.cpp -o "$SCR/finite.so"
for name in srange trange energetic mixed
do
    python -B later.py 500 "$name" 1 32
    python -B later.py 250 "$name" 1 12
    python -B later.py 250 "$name" 13 19
    python -B later.py 250 "$name" 20 32
done
python -B later_review.py
```

The srange and trange rows use the matching 640-tide arm 6 from settling. Shorter rows use the original 160-tide arm 6. The s trials explicitly separate water volumes and the t trials add an effective diffusivity driven by the computed tidal range in the idealized channel and velocity variance. Steady shear is a separate comparator. Common means complete across four extended trials. Settled requires both comparable methods to meet the original convergence condition. Shift and maximum compare the 640-tide limit with its own 160-tide result in km. Other rows leave those diagnostics at zero. In the deletion calculation each estuary receives one vote and negative means a smaller absolute error than its matched control. Edge cases touching the end of the simulated reach are counted. All are retrospective comparisons against historic estimates, separate from Delta monitoring records.

