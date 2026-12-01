# Salt at several depths along the Nieuwe Waterweg and the Nieuwe Maas (#179)

Two scripts: `profiles.py` reads Rijkswaterstaat's sensors (below), and `experiment.py` runs the layered block on the Rhine-Meuse network against them (further below).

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

## The experiment: 1, 2 and 3 layers against the single layer

`experiment.py` (the design's sections 5 and 8) carves the Nieuwe Waterweg, the Nieuwe Maas and the western Oude Maas out of the network as the layered block (`fdmr_plugins.layered`, `fdmr_py.Layered`). It couples the block to the rest of the network each step and scores both against the sensors at their own levels.

```
python tools/validation/salt_wedge/experiment.py cut --cache <dir>
python tools/validation/salt_wedge/experiment.py fit --train 2022-10-01 --test 2026-11-13 --days 14 --cut-km 34.5 --layers 2 --cache <dir> --out <file>
python tools/validation/salt_wedge/experiment.py merge <file> ...
```

- **`cut`** applies the owner's cut rule to each station's June-October records.
- **`fit`** sets the block's constants on the training fortnight, then scores the test fortnight, held out, at the Kinderdijk node and at each `--cut-km`. Give `--single` to score the single-layer network too, and `--layers 1` to run one layer unfitted. Runs for different layer counts can go side by side, each with its own `--cache` and `--out`.
- **`merge`** gathers their files into `results.json`.

It needs the model's package with `fdmr_py` built with its default `layered` feature, and the network (Rijkswaterstaat's API, KNMI's hourly wind). One 21-day run (7 days' spin-up and a fortnight) on 200 m cells takes 3.5-6 minutes of one core with 2 layers and 4-8 with 3. A full `fit` for one layer count, 12 training runs and 2 test runs, takes 1-1.5 hours, in under 1 GB of memory. The three layer counts side by side, as run for the design's section 8:

```
python tools/validation/salt_wedge/experiment.py fit --train 2022-10-01 --test 2026-11-13 --days 14 --cut-km 34.5 --layers 1 --single --cache <dir1> --out <r1.json> &
python tools/validation/salt_wedge/experiment.py fit --train 2022-10-01 --test 2026-11-13 --days 14 --cut-km 34.5 --layers 2 --cache <dir2> --out <r2.json> &
python tools/validation/salt_wedge/experiment.py fit --train 2022-10-01 --test 2026-11-13 --days 14 --cut-km 34.5 --layers 3 --cache <dir3> --out <r3.json> &
wait
python tools/validation/salt_wedge/experiment.py merge <r1.json> <r2.json> <r3.json>
```

That is three cores and under 3 GB, for about 1.5 hours.

## Candidate laws on the Rječina's surveys

`rjecina.py` refits and scores the candidate interfacial-friction and entrainment laws (the design's section 4a) against Krvavica, Travaš and Ožanić's 22 steady surveys of the Rječina's wedge (2016, ref:krvavica2016efm, Tables 1 and 2):
- the tables are cited data in `rjecina_tables.json`, transcribed from the paper's pages and checked by λi = (u*/Δu)² on every row;
- the fits go to `rjecina_fits.json`.

It needs numpy and nothing else, and runs in a second.
