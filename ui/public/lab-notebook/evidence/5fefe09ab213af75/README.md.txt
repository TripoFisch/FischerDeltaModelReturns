# Currents and sediment at different heights

The [current test](current.md) uses acoustic measurements at three locations upstream of Benicia. The [vertical comparison](vertical.md) uses Benicia itself. The two studies provide different evidence about lower-layer water. Neither measures suspended sediment discharge across the section.

## Seasonal current records

Refer to the [earlier velocity and conductance records](../bay_bed_density_20261229/reproduce.md) and [sensor labels](../bay_bed_density_20261229/sensors.json). The current archive contains USGS profiles for 1–28 August 2021, January 2022 and August 2022 UTC. Use only the supported bins and locations from the earlier study. The bearing routine writes pairs with positive velocity inland. Here velocities are positive seaward, lower half first. Flood is negative. Turning times use linear interpolation between 15-minute measurements with two points on each side. The time offsets below the observation interval are estimates.

The lower displacement ratio is the sum of signed lower velocities divided by the sum of their simultaneous two-half means, after selecting a direction by that mean. Each row is 900 seconds. The sum can include an opposing bottom current and need not remain between zero and one. This differs from the median distance of a complete uninterrupted excursion. The test of halving uses both halves of each record and the slack sensitivity.

Conductivity is an independent diagnostic. We take the same 28 days after trimming the two administrative days of the earlier extraction. We retain only approved paired 00095 observations with no qualifiers. At CM31 the second conductivity series lacks a sensor height. The earlier identification check flagged this. We excluded that series from stratification comparisons after an initial diagnostic read assigned the second value to the other layer. All CM31 acoustic velocities remain in the test.

## Benicia measurements

The [sediment archive guide](../ssc216_memory_20261230/README.md) defines W, ARCHIVE and REF. Upper and lower values at the same quarter hour are required for every combined observation. Temperature and conductivity classify observations only. The vertical forecast predicts each parameter from its own earlier pairs. The earlier [sample file](../delta_ssc_field_20261230/samples.csv) supplies a different check from paired laboratory samples within 15 minutes. Warm means May through October by the sample archive's fixed Pacific standard clock. The two seasonal sample counts are small.

ARCHIVE contains the earlier station database. REF is the independently frozen verification backfill for the last start. No reading dated after issue enters training. Recorded arrival time at the server fails the input test for every origin. The forecast scores use timestamps of collection and cannot validate a real-time forecast. A provisional observation remains in the comparison. The 5% conductivity and 10% sediment stresses are hypothetical systematic offsets, not standard errors.

## Offline reproduction

Use a fresh existing private directory for ST, the pinned observed.zip as PROFILE and the original conductivity files identified by [these receipts](../bay_bed_density_20261229/water.json) under RAW. No downloads are made. Use the same native, Python and local input environment as the sediment guide. Work at the repository root with OUT set to a new private directory.

~~~sh
V=tools/validation
D=$V/ssc216_watercolumn_20261230
export ST
export PYTHONPATH="$D:$V/bay_bed_density_20261229:$V/ssc216_benicia_20261230:$V/ssc216_signal_20261230:$V/ssc216_memory_20261230:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$D/check_column.py"
python -B "$D/current.py" "$PROFILE" "$RAW" "$OUT/current.json"
python -B "$D/vertical.py" "$W" "$ARCHIVE" "$REF" "$OUT/vertical.json"
cmp "$D/current.json" "$OUT/current.json"
cmp "$D/vertical.json" "$OUT/vertical.json"
~~~
