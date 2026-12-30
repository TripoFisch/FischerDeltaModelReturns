# A route that does not need fitted travel fractions

A mismatch while reproducing the [inventory experiment](../budget216_inventory_20261230/README.md) exposed a constraint in the earlier [inlet research harness](../budget216_inlets_20261230/README.md). It tried to fit route weights before running even a fixed travel mix. On three delayed Freeport cases the fit lacked training history, so every candidate reverted to the held mean. The fixed estimate has predetermined weights and needs its actual travel history only.

Here the fixed route is evaluated separately on a sealed prefix, preserving the prior three-hour fill limit and all flow and closure requirements. Its results agreed with every prior supported estimate. The three recovered calculations had complete direct delivery support under those rules. This corrects a research eligibility problem. None of the operating solver or provider logic is changed.

## The three recovered November 19 cases

These RMSE values in m³/s cover just this start. Earlier records retain the fallback they actually ran.

| Reporting lag | Day-one hold | Direct fixed | All days hold | Direct fixed | All days single speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 hours | 138.79 | 110.51 | 103.07 | 96.75 | 98.21 |
| 12 hours | 165.89 | 146.64 | 117.11 | 110.16 | 109.89 |
| 24 hours | 155.20 | 142.19 | 110.99 | 106.11 | 106.44 |

For Freeport the new direct eligibility passed the individual inlet screens at all six reporting ages. At one-hour lag the original estimate was already supported. First-day and full-period RMSE remained 29.72 and 63.42, against 43.23 and 65.54 holding the previous centered mean. The 25-hour windows retain the earlier limitations on first-day and gap coverage.

At Vernalis full 14-day error declined from 11.33 to 11.23 m³/s, below a 1% gain. Its nominal full-period safeguard failed. Both methods therefore failed the joint two-inlet rule. All 84 age, station and issue combinations supported direct computation. The largest relative volume residual was below 5 × 10⁻¹⁵, with no negative selected rates. The decisive extra cases all came from one event. Moving the issue dates is essential before drawing a broader conclusion.

## Reproduction

Use the [preceding setup](../budget216_advisory_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BF=$V/budget216_feasibility_20261230
export PYTHONPATH="$PWD/$BF:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BF/check_support.py"
python -B "$BF/support_gate.py" "$REF" "$OUT/feasibility.json"
cmp "$BF/results.json" "$OUT/feasibility.json"
~~~
