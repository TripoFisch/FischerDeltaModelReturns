# Finite pulses restore the late Colusa balance at a cost

On November 19 at Freeport, the one-path fallback retained the original mask. All other cases could use the observed mixture or its fixed-fraction fallback. The flow feeding each modeled river was changed explicitly after cutoff. The residual at the outlet retained its original value, except where a negative one-way forecast had to be limited to zero. All 105 cases remained covered.

| Inlet behavior | Four deficits, first day | Four deficits, full | Other nine, first day | Other nine, full |
| --- | ---: | ---: | ---: | ---: |
| Current value continues | 21.03% | −1.62% | 19.56% | 10.33% |
| Immediate pulse end | 13.73% | 0.44% | 13.61% | 0.10% |
| Return over a travel time | 20.45% | −0.004% | 17.07% | 0.52% |
| Return to the recent mean | 18.32% | −8.60% | 12.13% | 11.07% |

Positive numbers mean smaller station-normalized RMSE than holding the receiving gauge. Ending the pulse immediately reduced Colusa from 45.354 to 24.740 m³/s compared with 25.542 for holding. It forfeited nearly all the longer gain at Ripon. Gradual decay over one travel time helped the first day at Vernalis on every start, cutting 4.541 to 2.036 m³/s. At Ripon it cut 1.508 to 0.671 on six starts. At Marysville the full-period gain of 0.00035% is effectively indistinguishable from holding even though the numerical direction is positive. Three numerical improvements alone cannot justify a change.

The baseline and late comparisons remain in results.json. The [common output conventions](../budget216_paths_20261230/README.md) apply to the daily counts and balances. The inferred input volumes belong to different boundary assumptions. None is a verified diversion measurement.

## Reproduction

Use the [preceding setup](../budget216_paths_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
K=$V/budget216_finite_20261230
export PYTHONPATH="$PWD/$K:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$K/check_finite.py"
python -B "$K/finite_boundary.py" "$REF" "$OUT/finite.json"
cmp "$K/results.json" "$OUT/finite.json"
~~~
