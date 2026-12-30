# Which river source has same-site field sampling?

The scheduled Sacramento input uses USGS 11447650 at Freeport. The historic 80154 response includes that exact agency identifier and site name. The San Joaquin input uses CDEC MSD at Mossdale. No Mossdale name appears. The region description places the optical gauge about 20 km downstream of Vernalis. Assigning the 391 Vernalis records to Mossdale would introduce an unmeasured change along that reach.

This screen uses no concentration or downstream scoring data. The [collection study](../ssc216_freeport_spread_20261230/protocol.md) tests only the matching Sacramento station. No location search or online retrieval is needed.

## Reproduction

Follow the [archived field setup](../ssc216_grain_evidence_20261230/README.md). Run with the repository virtual environment from the checkout root. WEB denotes the historic public reply directory containing the verified earlier.csv, and OUT is new scratch. The archived [source manifest](../delta_ssc_field_20261230/sources.json) pins the exact response. A fresh request may contain revised records.

```sh
T=tools/validation
A=$T/ssc216_river_bottles_20261230
export PYTHONPATH="$PWD:$PWD/$T/delta_ssc_field_20261230:$PWD/$T/ssc216_grain_evidence_20261230:$PWD/$A:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$A/check_river_sites.py"
python -B "$A/river_sites.py" "$WEB" "$OUT/sites.json"
cmp "$OUT/sites.json" "$A/sites.json"
```

The screen is limited to collection before October 2026. A match supports a follow-up on intake sampling. It does not validate an optical conversion, incoming mass rate or downstream model.
