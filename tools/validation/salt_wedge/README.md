# Salt at several depths along the Nieuwe Waterweg and the Nieuwe Maas (#179)

The data the two-layer salt-wedge block (`docs/design/salt-wedge.md`) is to be tested against: Rijkswaterstaat's chloride and conductivity at fixed sensors set at several levels, read from its WaterWebservices API (DDAPI 2.0, ref:rws_ddapi). The API is public and needs no key.

```
python tools/validation/salt_wedge/profiles.py inventory --json <file>
python tools/validation/salt_wedge/profiles.py fetch rotterdam.lekhaven 2026-10-30 2026-11-27 --out <file.csv>
```

- **`inventory`** counts each station's readings by quantity, sensor level and year. It makes one request per station and quantity, about a minute each, so the twelve default stations take about 40 minutes.
- **`fetch`** writes one station's readings over a period as a CSV: `time_utc, depth_cm_nap, chloride`. Each sensor's level is kept apart, and the requests are made 30 days at a time.

Nothing is written into the repository: the counts and the readings go where `--json` and `--out` say. What the inventory found on 30 Nov 2026 is in the design's section 10.

How readings are read:
- only values with no averaging applied;
- quality codes above 50 dropped;
- chloride above 40 000 mg/L dropped as a fill value;
- a sensor's level is its `Bemonsteringshoogte` (cm) on its `Referentievlak`. For the continuous sensors here that is NAP, a fixed level. The old bottle samples are at 1 m below the moving surface (`WATSGL`), and a few 1976 samples are 1 and 2 m above the bed (`BODM`).

The inventory's counts are per sensor: Lekhaven's three sensors each gave 145 readings on 20 Nov 2026, one every 10 minutes (checked by `fetch`).

The parsing is tested offline in `python/tests/test_wedge_profiles.py`.
