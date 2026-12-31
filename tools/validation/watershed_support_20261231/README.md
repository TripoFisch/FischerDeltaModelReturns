# Which water reaches the canals?

**Finding** — In the 31 December 2026 01:15 UTC archived cycle the two Delta versions had different fields, but the alternate version inherited the reference canal files. The private replay traces this to the network selected when the canals were built. A guarded candidate derives the canals from the network in the same version. This supports a source-correctness change. Its forecast skill still requires independent verification.

## Whole-watershed support

The [coverage report](coverage.json) checks every published time strictly after 01:15 UTC and through 01:15 UTC on 14 January 2027. That is a regional model window. The archived issue was assembled at 02:23 UTC, so its first samples are already in the past. They cannot count as forecasts. For hourly reaches, 336 exact knots occur inside the stated window, ending at 01:00 UTC. The 15-minute reaches have 1,344. Source clocks can differ from the regional clock. The Rust decoder independently reproduced the first and last sampled day of each family, including missing values.

| What the alternate version carried | Available flow | What still needs attention |
|---|---|---|
| 15 rivers, 1,295 cells | 1,344 samples at every cell | Eight reaches lack temperature fields. The discharge versus area times speed relative RMS discrepancy was below 0.002% on each river. |
| Sturgeon Delta, 553 channels | 1,344 samples | Distinguish the channel fields and the 3,109 storage pools from zero-volume junctions. The latter have no pool concentration. |
| Bay, 8,170 nodes | 336 hourly depth-mean samples | Separate surface and bed velocities cover only 22 hours. Direct wind covers 44. Two node-times have nonpositive water depth. |
| Coast, 1,217 nodes | 336 hourly depth-mean samples | The last 287 samples have unchanged three-layer temperature, salinity and wind within 0.001 in their own units, including the final source sample. |
| Canals, 275 cells | 336 hourly samples | Archived versions had identical fields. All 279 instantaneous junctions have no stored water volume. |

The missing river temperature families are Bear, Cache, Cosumnes, Merced, Mokelumne, Putah, Yolo and Yuba. All 15 river routes reach the ocean in the parcel graph. Both versions have 18 handoffs, 25 supported cuts into the Bay, 66 common Bay and coastal edges, and four export routes. A traversable parcel graph does not validate hydraulic continuity or a forecast. The Sturgeon view still uses NOAA-derived Bay and coastal flows and extensions.

## Source diagnosis

The [two direct replays](replay.json) used the existing canal algorithm in isolated directories. An ordinary reference replay reproduced all 45 original forward day files exactly. Substituting the Sturgeon Delta while holding geometry and the intake rule fixed reproduced 15 node files, with small differences in encoded channel flow and substantial differences in chemistry. The Sturgeon input lacks the reference's `ri_e` stratification indicator. The alternate canal omits that indicator.

| Pump or route | RMS change in conductance (µS/cm) | Temperature (°C) | Suspended sediment (mg/L) | Cell-hours without adequate input history |
|---|---:|---:|---:|---:|
| California Aqueduct | 21.73 | 0.310 | 2.265 | 0 of 36,624 |
| Delta-Mendota | 20.50 | 0.306 | 2.305 | 0 of 36,288 |
| Contra Costa | 7.30 | 0.566 | 0.393 | 23 of 4,032 |
| North Bay | 0.18 | 0.397 | 0.000 | 0 of 15,456 |

These differences compare simulations. They say nothing about which follows the sensor better. The Delta starts at 16:00 UTC on 24 December in the alternate and at 00:00 UTC on 17 December in the reference. Where the volume pumped since the alternate start is too small to reach a cell midpoint, earlier water is unknown. The original approximation repeats the first value. The candidate marks those concentrations unavailable while still carrying discharge. The count is 24 after the Delta's own 00:15 UTC issue and 23 after the regional 01:15 UTC issue.

## Candidate and safeguards

The [candidate rehearsal](variant.json) builds both versions with a disposable copy of the observation store and a scratch-only ledger. It exercises derived outputs and the native field conversion and checks all unaffected files byte for byte. All 92,377 supported cell-hours match a direct Sturgeon replay for conductivity, salt and temperature. The largest sediment difference was 0.000258 mg/L, within encoding precision. The two versions now each identify the Delta and canals as their own reaches. The variant ledger recorded 5,841 Delta values and **zero** canal observations or predictions. The rehearsal verified that an incorrect publication token certified no records and that a simulated published issue could not be overwritten. No real publication or promotion occurred in this test.

The [dependency and donor checks](../../../python/fdmr_runner/version_canals.py) use the declared handoff, the supplying version's exact physical geometry, the matching clock and the named exports. They reject inconsistent or ambiguous outlets, invalid pumping and incomplete donor samples. The canal metadata record the version, donor ID, geometry digest, ordered source digest, source times, donor slots and counts of unsupported early water. The assembled version reads the new data before deriving diagnostics and collecting forecast samples. Any failure leaves the affected version out of the new cycle and records a problem. Existing cycles, prior forecasts and the reference source stay untouched.

The initial candidate uses the same mean of adjacent channels as the reference algorithm. The explicitly stored Clifton Court pool differs from its three connected channels by 41.00 µS/cm RMS, 0.406 °C and 4.71 mg/L on the 1,344 paired Delta times. This justifies a separate test of the concentration that actually leaves the forebay. No new pool rule is selected here.

## Reproduce privately

Use a Python environment with the built field reader and the same private archive and station snapshot. Set `CYCLE` to the complete 01:15 issue containing the reference and `versions/ours`. Give each command a fresh output filename. The rehearsal copies inputs to a new scratch directory, simulates ledger receipts there and discards only that scratch directory. It requires enough local space for a copy of the archived issue and store. Execution times in the receipt are machine dependent.

```sh
export PYTHONPATH="$PWD/python:$PYTHONPATH"
d=tools/validation/watershed_support_20261231
region=regions/sf-bay-delta
python -B "$d/support.py" "$CYCLE" "$NEW_REPORT"
python -B "$d/canal_replay.py" "$region" "$CYCLE" "$NEW_REPLAY"
python -B "$d/rehearse.py" "$region" "$CYCLE" "$STORE" "$NEW_CHECK"
python -m pytest -q python/tests/test_version_canals.py python/tests/test_canals.py python/tests/test_versions.py python/tests/test_ledger.py python/tests/test_native_fields.py
```
