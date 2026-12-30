# How much of the update history survives?

The [stored observations](../../../python/fdmr_store/__init__.py) retain the latest write for a measurement time. An existing record can therefore look newer than the operator's first copy. The test reconstructs the information visible using those final timestamps, never assuming missing original versions. A complete downloaded history can arrive in a single batch. An update counts once if its most recent observation moves the measurement clock forward, regardless of the number of older samples that arrived with it.

| Input family | Valid target records | Surviving writes by the end | New latest times | With prior within 2 hours and 12 samples in the prior day |
| --- | ---: | ---: | ---: | ---: |
| USGS | 196,166 | 28,072 | 4,211 | 4,210 |
| CDEC main and branch | 58,665 | 6,674 | 1,198 | 1,198 |
| CDR, RCS, FWB, FRE | 3,291 | 0 | 0 | 0 |

Every surviving-clock update occurs in the November 19 window. Twenty-one USGS and seven CDEC stations supplied at least 100 advances each with a preceding observation within two hours. Only the November 25 exceptional USGS 11303500 quarter lacked same-station context on this clock. The other six test windows have observations, but their surviving write times occur after those windows. The separate [bypass archive](../budget216_bypass_20261230/README.md) was acquired after the open overlap. It is available only for the idealized-delay comparison.

Under the surviving timestamps, 622 USGS and 802 CDEC aligned quarter-hour opportunities had a latest reading more than two hours old. This includes the period after the exceptional point where contemporaneous revisions are unknown. The actual service's history cannot be deduced from this count.

An independent sensitivity holds every report for 15 minutes after its measurement. On this idealized clock USGS provides 196,021 advances, CDEC 58,623 and the signed bypass panel 3,288. All three families then pass the minimum context screen. That comparison provides opportunities to study the effect of a quality flag. It supplies no contemporaneous receipt evidence. Empty stations remain counted explicitly.

## Evidence

In results.json, surviving is the final recorded timestamp scenario and quarter is the uniform latency sensitivity. The field at_least_100_stations counts the stations with at least 100 eligible advances, not a target of 100 different stations. Delivery age bands are mutually exclusive. The number of aligned opportunities comes from the interval length and includes unsupported stations.

## Reproduction

Use the [preceding setup](../budget216_receipt_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AD=$V/budget216_admission_20261230
export PYTHONPATH="$PWD/$AD:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AD/check_frontier.py"
python -B "$AD/frontier.py" "$REF" "$OUT/admission.json"
cmp "$AD/results.json" "$OUT/admission.json"
~~~
