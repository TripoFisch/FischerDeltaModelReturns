# Projecting a two-height inlet estimate across mapped water

The [protocol](protocol.md) specifies which vertical and horizontal extensions of two concentration estimates were allowed. The [shoreline survey](../ssc216_section_20261230/README.md) describes the DWR terrain, fixed stage and mapped water. The [sample metadata check](../ssc216_fork_20261230/README.md) explains why installation depth is uncertain. The [input study](../ssc216_memory_20261230/README.md) supplies the three earlier wake forecasts and real observational limitations. This is a terrain sensitivity. The station does not measure cross-section flux.

Each forecast supplies two values at fixed nominal heights of 19 and 71 ft above the bed. Within that interval we either interpolate linearly or vary log concentration in proportion to log of the depth below the surface divided by height above bed. This bounded Rouse-shaped curve passes through the forecasts exactly. Below and above those heights we retain the nearest concentration. A reversed pair remains reversed and cannot be taken as an equilibrium settling profile. No profile estimate is a license to move the station.

The vertical current is either logarithmic or the steady profile of the [eddy-matched wall](../ssc216_wall_20261230/README.md). The whole-column estimates apply this distribution by fractional depth at each lateral location. A surface-following profile instead uses metres below the surface. A bed-following profile uses metres above the local bed. Shallow water can then see a very different concentration. The station-to-column transform is an idealization because the actual mixing geometry is not known. Nominal installation depth scenarios come from sample metadata, independently of the observed optical errors.

The quadrature splits each wet vertical at both sensor heights and the zero of the clipped logarithmic profile before applying Gauss–Legendre weights. The vertical interpolation coordinate is then represented on a uniform grid. The grid spacing is 1/256 and 1/512 at the two resolutions, including both endpoints. The result is the integral of concentration against vertical velocity, with each lateral water column weighted by a depth-to-the-five-thirds conveyance approximation. Dividing by the integral of velocity makes this a concentration supplied to the original stage-boundary flow. No extra volume is added. The integrated sediment supply can change, and the ledger compares that mass with actual model input.

The projection report uses tr_linear, tr_rouse and tr_wall for the fractional-depth estimates. Each lateral alternative uses index 0, 1 or 2 for the shallow, central or deeper geometry. Earlier trials of simple shear and upper-only transport remain in the comparison. They are not new candidates.

## Reproduction

Use the original [water and optical environment](../ssc216_memory_20261230/README.md) and [survey archives](../ssc216_section_20261230/README.md) with INPUTS for the two terrain archives and WEB for the Benicia sample receipt. Reproduce the earlier input experiments first. Use a new private TR directory separate from MODEL to preserve the earlier depth-specific evidence. Use only trusted locally produced hydraulic pickles. Replays check the archived digests before loading them.

~~~sh
V=tools/validation
D=$V/ssc216_transect_20261230
export PYTHONPATH="$D:$V/ssc216_section_20261230:$V/delta_turner_maps_20261230:$V/ssc216_benicia_20261230:$V/ssc216_signal_20261230:$V/ssc216_memory_20261230:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$D/check_transect.py"
python -B "$D/section_load.py" "$INPUTS" "$WEB" "$TR"
for day in 10-18 11-02 11-19
do
  for key in both wake linear toponly
  do
    cp "$MODEL/$day-$key.json" "$MODEL/$day-$key.npz" "$TR/"
  done
  cp "$MODEL/$day-warm.npz" "$TR/"
  python -B "$D/section_load.py" "$W" "$ARCHIVE" "$TR" "$day"
done
python -B "$D/verify_section.py" "$TR" "$OBS" "$OUT/transect.json"
cmp "$D/results.json" "$OUT/transect.json"
~~~
