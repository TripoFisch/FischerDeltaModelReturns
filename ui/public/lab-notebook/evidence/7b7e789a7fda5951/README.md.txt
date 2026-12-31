# One independent pressure and current forecast

The seal was complete **before the first verification sample**. No forecast was changed when an observation went missing. The 14-day clock starts at 06:00 UTC on 31 December 2026. The lock uses only measurements and acquisitions through 05:00. A complete first day cannot be scored before 1 January 2027 at 06:03 UTC. The full comparison cannot be scored before 14 January at 06:03 UTC. The extra three minutes allow the current observations either side of the last nominal sample.

| Private record | Sealed UTC | What is available |
| --- | --- | --- |
| [Pressure receipt](pressure-0600.receipt.json) | 05:06:33 | 12 of 13 USGS sensors, two primary density differences and one separate sensitivity |
| [Current receipt](currents-0600.receipt.json) | 05:08:24 | Four PORTS sites, 168 predicted vectors per site and method |

These are **predictions awaiting measurements**. The Alcatraz sensor provided only 357 of 672 pairs in the preceding week. Its latest available sample was 27 December at 23 UTC. We withheld that sensor and its density difference with Richmond. A Pier 17–Richmond sensitivity is separately identified. It cannot verify the Alcatraz–Richmond comparison.

The [station plan](PLAN.md) and [current plan](CURRENT.md) are separate from the earlier Delta experiment. The body of water around a gauge need not behave like the nearest model cell. For that reason the calculation retains two section widths and the original instrument depths and ranges. Martinez's side-looking sensor cannot confirm vertical shear. Its shelf geometry remains uncertain, as documented in the [survey check](../martinez_shelf_20261231/README.md).

For currents, the comparison starts from the Sturgeon field issued at 01:15 UTC and published before the 05:00 cutoff. Its direct NOAA source extends through 1 January at 21 UTC. The archive contains Sturgeon's boundary correction and later extension. The test compares its published depth mean with alternative ways of distributing the **same transport** within the section. It does not supply an independent NOAA forecast. A direct NOAA comparison is N/A here.

## How the private verification works

No service was installed and no public forecast was replaced. The numerical predictions stay in private research storage. Copies of the receipt digests are embedded in verify.py. The scorer verifies those digests, the entire prediction payload, site coverage, deployment identity and time window. It refuses early scoring. Keep the receipts unchanged when adding subsequent scores.

Start from the project root in the research environment described by the [earlier buoyancy study](../bay_buoyant_exchange_20261231/README.md). Use Python 3.11 or later with the compiled model extension and native reach reader. Set SCRATCH to the folder containing mesh-history, gauge219 and native-cycle. The two private forecasts are already sealed in gauge219. The historical control needs the published 01:15 cycle, the original observation store and the original numerical ledger. It rebuilds predictions in memory only. The first call below checks exact reproduction and synthetic controls.

```sh
set -eu
P=tools/validation/bay_pressure_receipts_20261231
B=tools/validation/bay_buoyant_exchange_20261231
R=tools/validation/bay_current_layers_20261231
Q=tools/validation/bay_exchange_20261231
export PYTHONPATH="$PWD/$P:$PWD/$B:$PWD/$R:$PWD/$Q:$PWD/python:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -BPs "$P/controls.py" "$SCRATCH/mesh-history" "$SCRATCH/gauge219" \
  "$SCRATCH/native-cycle/versions/ours" "$LEDGER"
```

Verification needs a new, complete, consistent observation-store snapshot at STORE, an unused output path at REPORT, and a fresh NOAA observation directory at PORTS. Keep original and revised verification snapshots separate. Use only actual observed currents with the same station IDs, instrument metadata, metric units and UTC response format as [the profile study](../bay_current_layers_20261231/profiles.py). A station metadata file has the station ID and .json suffix. The associated current files start with the same station ID followed by an underscore and end in .json.gz. Include the three-minute brackets at the start and end. An absent metadata file or deployment change withholds that site. No tide predictions stand in for observations.

```sh
python -BPs "$P/verify.py" "$SCRATCH/gauge219" "$STORE" "$PORTS" "$REPORT"
```

A full score requires all 14 complete days to satisfy the coverage rules. Preserve each unavailable comparison. The same issue can be checked again only on the same locked arrays, with later observations and a distinct output path. There is no required update to the operational forecast for this study.
