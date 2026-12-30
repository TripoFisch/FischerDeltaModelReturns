# What stage drop would the observed surplus require?

Nine measured spans remained after matching both archives. The longest ran for 93 hours from November 27 at 11 UTC to December 1 at 08 UTC. This continuous interval avoids treating an unobserved gap as a measured zero. On the middle reach the expanded control volume had 22.38 million m³ more water out than in. The exterior through Freeport had a 14.27 million m³ surplus.

| Measured reach | Centerlines | Mapped water within 250 m | Fall if only mapped water drains | Opposing 5% stress |
| --- | ---: | ---: | ---: | ---: |
| Wilkins, Boyd's, Bear to Verona | 116.85 km | 10.03 km² | 2.23 m | 1.42 to 3.04 m |
| Larger exterior through Freeport | 265.45 km | 29.47 km² | 0.48 m | 0.18 to 0.79 m |

These conditional falls apply to the uninterrupted 93 hours. Real flows need not drain the channels this way. Additional wet ground, canals omitted from the river lines or unobserved through-flow could change the calculation. A half-metre drop to supply the middle surplus would need 44.76 km² of active water. Increasing the mapped-water search to 1,000 m on both sides identified 10.25 km². Counting the entire 250 m corridor, including dry land, would give 57.58 km². We do not know the active area or stage history from this test.

Over the full 250.75 measured hours the middle surplus was 78.52 million m³. A net imbalance in the opposite direction averaging 656 m³/s during the 33.25 missing hours would be necessary to return the cumulative balance to zero without other terms. That figure describes the rate required by the arithmetic. It supplies no measured discharge during a gap. The covered-period equivalent stage sum is not an observed end-to-end drop.

## Geometry and source limits

The [mapped water](../../../regions/sf-bay-delta/display_water.json) comes from © OpenStreetMap contributors via [Protomaps](https://protomaps.com/), zoom 14. The branch axes in this test are unmodified river centerlines used for source accounting. The published drawing can incorporate [additional mapped paths](../../../regions/sf-bay-delta/river_paths.json). The middle-reach axes fall within mapped polygons along 71.85% of the Sacramento, 98.64% of the Feather and only 35.70% of the Bear. The inventory therefore cannot establish that water is absent or that the active surface is fully represented. Branch endpoints stop roughly 75 to 118 metres from their receiving lines. No artificial link or width was added.

In results.json each three-value stage or area list gives the nominal, lower and upper gauge-stress case in that order. The missing-hours offset uses the same order with the opposing sign. All area and level numbers are conditional on the selected control surfaces.

## Reproduction

Use the [preceding setup](../budget216_bypass_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
Q=$V/budget216_storage_20261230
export PYTHONPATH="$PWD/$Q:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$Q/check_inventory.py"
python -B "$Q/inventory.py" "$REF" "$OUT/storage.json"
cmp "$Q/results.json" "$OUT/storage.json"
~~~
