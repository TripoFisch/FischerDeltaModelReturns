# Sacramento diversions during the Colusa balance test

The [Bureau of Reclamation delivery index](https://www.usbr.gov/mp/cvo/deliv.html) links the [2026 diversion table](https://www.usbr.gov/mp/cvo/vungvari/table_21_2026.pdf), [district deliveries](https://www.usbr.gov/mp/cvo/vungvari/table_27_2026.pdf) and [river flows](https://www.usbr.gov/mp/cvo/vungvari/table_29_2026.pdf). The text reviewed on December 30, 2026 contained only two monthly entries and a total for each relevant intake. It did not identify any usable August through December volume at the intake. The text extraction did not resolve all month positions and no page image was available. A missing or uncertain month remains unassigned. An updated official table may resolve the gap. The manual inventory preserves the exact reviewed limitations.

The timing screen has adequate gauge hours in September, October and November. The paired coverage of those civil months was 93.3%, 93.5% and 83.9%. August and December were partial. November contains 721 civil hours because the clocks changed. No month has both identified diversion and adequate coverage. The preregistered rule stops the comparison there. Allocating a capacity, entitlement, canal turnout, river discharge or absent field as an intake would create an unsupported correction.

## Reproduction

Apply the [source](../budget216_sources_20261230/README.md) and [balance](../budget216_balances_20261230/README.md) setup, then run the offline coverage check. It reads the frozen review of the agency pages from documents.json. It does not fetch updated records.

~~~sh
D=$V/budget216_river_withdrawals_20261230
python -B -m pytest -p no:cacheprovider -q "$D/check_coverage.py"
python -B "$D/timely.py" "$REF" "$OUT/overlap.json"
cmp "$D/overlap.json" "$OUT/overlap.json"
~~~
