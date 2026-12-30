# One provisional reading and an incomplete hour at Vernalis

Changing from whole hours to quarter hours changed the error of the held Vernalis discharge even though the held value was identical at all seven starts. The two archived copies agree on every examined record. The incomplete hours had a disproportionate effect on the result.

| Observation time after the hour | Available readings | All readings RMSE | 2,333 complete hours RMSE |
| --- | ---: | ---: | ---: |
| 15 minutes | 2,342 | 9.896 | 9.914 |
| 30 minutes | 2,344 | 9.893 | 9.915 |
| 45 minutes | 2,346 | 14.814 | 9.921 |
| Whole hour | 2,343 | 9.904 | 9.924 |

All rates are m³/s. On November 25 at 20:45 UTC the absolute difference from holding the original reading was 534.056 m³/s. This one provisional reading contributed 95.91% of squared hold error in the last start and 23.70% across the seven starts. It lies in an hour with at least one unavailable reading. The comparison does not establish an instrument fault. None of the one-quarter or short-group rules using immediate bounding measurements identified an excursion at Vernalis even at the 5% sensitivity. A check that needs adjacent measurements can miss an event next to a gap.

The official comparison in this study retains all 9,375 measured targets. The held RMSE was 11.330, mean absolute error 6.660 and median absolute error 3.370 m³/s. The stable-step trial reduced RMSE by 3.42%. Comparing only matched complete hours is a separate support sensitivity. It is not used to revise the primary score. Source qualifiers, days, phases, event counts and absolute deviations remain in results.json. The observations were used only for the permitted four stations and the earlier seven dates.

## Reproduction

Use the [preceding setup](../budget216_inlets_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
YD=$V/budget216_clock_20261230
export PYTHONPATH="$PWD/$YD:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$YD/check_phase.py"
python -B "$YD/phase_review.py" "$OP" "$REF" "$OUT/clock.json"
cmp "$YD/results.json" "$OUT/clock.json"
~~~
