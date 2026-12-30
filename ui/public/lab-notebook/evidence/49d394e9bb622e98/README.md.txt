# A bank cannot release water it never received

This trial leaves the original inflows, water in transit and signed exchange untouched. Each bank rule can change the outlet only by the exact change in its own water inventory. Results cover the original 105 cases and all clock and gauge stresses. The largest relative closure discrepancy was below 6.3 × 10⁻¹⁵.

A synthetic pulse caught an implementation mistake before any gauge comparisons. The first valve implementation counted the water it had just returned as incoming surplus. After the flow settled, that could keep recapturing the same water. The corrected rule sends the passive release downstream, compares only new flow with the requested rate for capture and subtracts the passive release before lending more. The original pulse, constant-flow, exhaustion and cutoff tests then passed.

| Rule | Four deficits, first day | Four deficits, full | Other nine, first day | Other nine, full |
| --- | ---: | ---: | ---: | ---: |
| Stable step without bank | 20.26% | 1.05% | 16.53% | 0.84% |
| Equilibrated side reservoir | 19.66% | 0.93% | 16.08% | 0.88% |
| Spill above current flow | 11.93% | 0.01% | 9.63% | 0.79% |
| Reversible, initially empty bank | 20.04% | 1.03% | 15.87% | 0.83% |

Positive percentages are normalized RMSE gains against a held outlet. The reversible bank passed three of twelve clock and gauge panels and three of seven omitted-date panels. It reduced the Stevinson first-day loss from 10.88% to 6.59%. At Colusa it worsened full-period error by 4.63% relative to holding. The unscreened spill rule increased that loss to 13.70%. None met all the robustness requirements.

## Water inventory

In million m³, the equilibrated reservoir at Colusa required up to 10.050 of unverified initial water. The reversible rule started empty in each period and held at most 0.625. Over the seven separate periods the reversible bank collected 3.807 and returned 3.217. The difference remains in the final inventories. Its peak occupancy was 0.060 at Vernalis and 0.005 at Ripon after rounding. This is a hypothetical demand for water storage, with no claim that those quantities could be held at the named sites.

The daily fields follow the [receipt convention](../budget216_paths_20261230/README.md). Each candidate's storage_change combines outstanding travel and bank changes. The bank_Mm3 summaries show the greatest initial, final and peak inventories over individual starts and sum intake and return across starts. Peak rate error remains in m³/s. Per-case records retain the original terms and individual bank ledgers.

## Reproduction

Use the [preceding setup](../budget216_signal_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
U=$V/budget216_bank_20261230
export PYTHONPATH="$PWD/$U:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$U/check_bank.py"
python -B "$U/bank_test.py" "$REF" "$OUT/bank.json"
cmp "$U/results.json" "$OUT/bank.json"
~~~
