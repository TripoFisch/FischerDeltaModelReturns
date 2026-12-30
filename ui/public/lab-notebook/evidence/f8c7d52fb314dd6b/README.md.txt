# Freshwater balances for the lower Sacramento and San Joaquin watersheds

For each reach the difference is the observed outlet minus the sum of its arriving inputs. The sign and magnitude are diagnostic. A deficit may include water diverted or returned elsewhere, inventory accumulated in the channel or aquifer, an incomplete map, unobserved tributaries, a timing error or a measurement problem. These calculations do not identify individual causes. The travel variants all preserve volume. None uses observed downstream flow to calibrate the speed.

## Main findings

The table uses starts with at least 252 of 336 common hours under all six timing choices. Rates are equal-start means. Volumes sum only the actual shared hours. Each row uses the nominal one metre per second travel sensitivity. The two stress columns count periods when a deficit remained under every timing choice with opposing percentage errors at all gauges. They are sensitivity tests, not instrument specifications.

| Segment | Starts | Outlet minus arriving inputs, m³/s | Gap, million m³ | Survives 5% | Survives 10% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sacramento from Bend to Colusa | 7 | −46.96 | −397.63 | 6 | 5 |
| Yuba to Marysville | 7 | −10.45 | −87.19 | 7 | 6 |
| Stanislaus to Ripon | 7 | −2.77 | −23.33 | 7 | 4 |
| Merced to Stevinson | 7 | −2.45 | −20.72 | 7 | 7 |

The whole San Joaquin budget showed extra flow at Vernalis under 5% stress on five starts. The shift at Crows Landing went both ways. The final three tests from Crows Landing to Vernalis had much more arriving via the outlet measurement than the upstream reach and two measured branches alone suggested. These main-stem balances cannot be added again to the whole-river balance. Neither a loss above Colusa nor an opposite sign near Verona proves the same water passed between them.

## Interpretation of the files

Each row of budgets.json uses adjacent exactly timed readings. A missing endpoint excludes that interval. A second test uses only complete groups of four quarter-hour trapezoids. It compares each group to a single hourly trapezoid with the same endpoints. Thermalito's hourly operating series does not support this test. For the four routes in the table the greatest difference between the two mean gaps on any one start was 0.024 m³/s or less after rounding.

For a fractional travel delay, an incoming hour contributes complementary fractions to adjacent arrival hours. The moving inventory is the sum of all the source contributions still in transit. Missing records make some queue levels unknown. The total change field is the signed difference over all common measured intervals. The direct inventory check sums changes only where both endpoint queue levels are known. A zero count means that the relevant queue cannot be checked on those intervals. A low relative discrepancy verifies arithmetic only.

The stress ratio is the signed imbalance divided by the sum of absolute incoming and outlet flows over covered hours. A negative ratio below −0.05 means opposing 5% perturbations cannot fully close that measured deficit. The equivalent per-kilometre diagnostic counts common parts of the downstream channel once and omits unmeasured feeder lengths.

## Reproduction

Use the [source setup](../budget216_sources_20261230/README.md). The source hashes, site keys and network geometry must match before the code can score a case.

~~~sh
B=$V/budget216_balances_20261230
export PYTHONPATH="$PWD/$B:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$B/check_ledgers.py"
python -B "$B/ledger_cases.py" "$REF" "$OUT/budgets.json"
cmp "$B/budgets.json" "$OUT/budgets.json"
~~~

The intervals use the observed future inflows at both ends. They do not demonstrate forecast accuracy. The gauge measurement and its issue-time availability are separate questions.
