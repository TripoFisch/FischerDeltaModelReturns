# Fixed coastal-current comparison

Read [RESULTS.md](RESULTS.md) for the numerical gain, observation weaknesses,
unchanged seven-day Gate fractions and interpretation limits. The single E1
candidate was selected from edge-flux inconsistency before radar/dye outcomes.

`plan.json` preserves the original declaration; `decision-amendment.json` makes
the pre-outcome screens explicit, and `declaration-receipt.json` qualifies its
manually typed timestamp. `time-operator-amendment.json` declares all three
clock interpretations before scoring. None is a calibrated forecast standard.

Canonical compute root is
`/srv/fdmr-compute/research/coastal-currents-20261204h`. Scripts take explicit
paths and write new output directories. They do not modify the runner, source
archives or production services.

```sh
python tools/validation/coastal_currents/inventory.py --original ORIGINAL_BAY_SNAPSHOT --repaired NEARSHORE_G_ROOT --plan tools/validation/coastal_currents/plan.json --out inventory.json
python tools/validation/coastal_currents/build.py --original ORIGINAL_BAY_SNAPSHOT --repaired NEARSHORE_G_ROOT --out NEW_FIELDS
python tools/validation/coastal_currents/score_radar.py --fields NEW_FIELDS --original ORIGINAL_BAY_SNAPSHOT --plan tools/validation/coastal_currents/plan.json --out NEW_RADAR_SCORES
python tools/validation/coastal_currents/prepare_replays.py --repaired NEARSHORE_G_ROOT --fields NEW_FIELDS --out NEW_SPECS --results NEW_REUSED_CONTROLS
python tools/validation/nearshore_join/launch.py NEW_SPECS/fresh-receipt.json NEW_NATIVE_OUTPUT --workers 24
```

The final replay scorer preserves the canonical h3 folder layout and uses
`nearshore_join/score.py`'s unchanged mass/fate definitions. Its h4 correction
only converts floating duration metadata to integer hour keys for calendar-end
aggregation. The original h3 summary and all native output remain archived.

## Reproduce scores without compute-server access

Verify hashes against `evidence/archive-manifest.json`, then extract all
`radar-vectors-*.tar.gz` and `analysis-and-source.tar.gz` into one empty directory.
Each is an independently valid archive. No concatenation of gzip fragments is
needed. With this checkout's Python dependencies available:

```sh
PYTHONPATH=python python tools/validation/coastal_currents/reproduce_public.py EXTRACTED --out reproduction.json
```

This reconstructs all primary, nearest-node, repeated-observation, source-overlap
and clock-sensitive radar panels using only public evidence. It preserves every
value on every score mask at the original dtype; unsupported dense values are
omitted. The retained reproduction passed 41,976 checks with zero discrepancies.
The three `dye-*.tar.gz` archives contain every hourly native trajectory for all
192 declared cases. The analysis archive includes the complete case receipt,
panels, paired differences and curves. Independent audits and their source
scripts are linked separately in the notebook.

The original dense observation pairs, source fields, failed first attempts and
exact runtime remain in the canonical compute archive. Raw WCOFS without seam
correction is intentionally an inconsistent-coupling diagnostic, not a proposed
production branch. No result establishes permanent export, independent
14-day forecast skill or validation of the deeper tracer carrier by surface
radar.
