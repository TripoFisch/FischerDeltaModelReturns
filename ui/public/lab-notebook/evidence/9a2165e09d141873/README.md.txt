# When does each branch supply the ebb at Benicia?

The [plan](protocol.md) fixes physical tolerances before comparing paired observations. The [survey](../ssc216_section_20261230/README.md) identifies the DWR terrain, mapped water, CDFW banks and USGS station metadata. The [water column study](../ssc216_watercolumn_20261230/README.md) defines sensor support and archive limitations. The upper and lower heights come from the regional sediment configuration. Without the exact installation location, vertical datum and current bed elevation, failure to cover a nominal height in a given grid cell is a reason to check the site.

The local terrain uses mapped wet cell centers and the specified elevation cuts. The first monitor row identifies the distance in metres to the nearest cell. The other rows count cells in the stated radii. Bands perpendicular to the channel 441 chord use the cross-section through the monitor. Band keys give the longitudinal shift from this section in metres and the swath length in metres. Conveyance assumes uniform roughness and slope. The minimum 454 fraction counts only its exclusive footprint. The maximum includes all overlapping nominal reach strips. This uncertainty alone precludes identifying the observed velocity from geometry.

Flow at node 360 is positive inward on every arm. A separate measurement at the modeled seaward end of 441 uses the usual seaward sign. A reversal between the ends means that the model draws from both ends or drains toward both ends in the same interval. The share of 454 uses absolute flow at the two interior ports. Only the quarters when 440 and 454 are both delivering and 441 is receiving can be used for the majority contrast. The difference is mean lower-minus-upper suspended sediment concentration under a 454 majority minus the same quantity under a 440 majority, in mg/L. Flow offsets index the modeled flow relative to the observed quarter. No flow record is wrapped around. These repeated time samples have substantial autocorrelation.

## Reproduction

Start from the [water column](../ssc216_watercolumn_20261230/README.md) and [survey](../ssc216_section_20261230/README.md) environments and the same INPUTS, WEB, W, ARCHIVE, REF and OUT variables. Use only the trusted pinned local pickles. They are checked against receipts before loading.

~~~sh
V=tools/validation
D=$V/ssc216_fork_20261230
export PYTHONPATH="$D:$V/ssc216_section_20261230:$V/delta_turner_maps_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$D/check_fork.py"
python -B "$D/fork.py" "$INPUTS" "$WEB" "$W" "$ARCHIVE" "$REF" "$OUT/fork.json"
cmp "$D/results.json" "$OUT/fork.json"
~~~

## Historical sample metadata

The [depth protocol](depth.md) checks only the original sample identities already retained in the [vertical analysis](../ssc216_watercolumn_20261230/vertical.json). The fixed station coordinate is shared by all selected rows. The activity coordinate, explicit vertical reference and total bed depth are absent. The hypothetical scenario adds the sample depth to the nominal height of the corresponding sensor above the bed. It asks whether the deepest terrain cell in each search radius could support that sum at any of the three reference water levels. This does not establish that the sample was collected at that cell or height. The separation between the reported sample depths can be checked without knowing total water depth.

Use the same environment as above, including the original Benicia CSV under WEB. The script checks the file before reading and verifies the original identifiers, feet and USGS parameter code against the earlier accepted samples. The first two commands check the unit conversion and produce the report.

~~~sh
python -B -m pytest -p no:cacheprovider -q "$D/check_depth.py"
python -B "$D/depth.py" "$WEB/11455780.csv" "$OUT/depth.json"
cmp "$D/depth.json" "$OUT/depth.json"
~~~

## Within-ebb control

The [registered follow-up](ebb.md) compares two sets of quarters on the same complete ebb. For each tide, take the difference between the two medians of lower-minus-upper concentration, ordered 454 majority minus 440 majority. A negative number means the observed vertical difference was usually smaller during the 454 majority. The accompanying time fraction uses the median quarter of each class in the same order, then divides by ebb length. A negative time fraction means 454 dominated earlier. Only the paired ebbs enter these counts.

A shift of either sign cannot take a sample from another tide. An ebb belongs to the week containing its midpoint. The switch analysis needs two successive observations of each class with no break between them and uses the two-quarter mean on each side. It reports the two directions separately and averages multiple switches of the same direction per tide. The signed differences always use the same class order. No reverse switch qualified. Both phase and branch remain viable explanations.

Use the fork input environment above. The follow-up temporarily substitutes its comparison for the original simultaneous analysis, so the origins, arms, sign convention and station records stay identical.

~~~sh
python -B -m pytest -p no:cacheprovider -q "$D/check_ebb.py"
python -B "$D/ebb.py" "$W" "$ARCHIVE" "$REF" "$OUT/ebb.json"
cmp "$D/ebb.json" "$OUT/ebb.json"
~~~
