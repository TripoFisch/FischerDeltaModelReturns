# Restore conductance checks at 17 Delta meters

Disabling the optional analysis had also stopped collection at some verification sites. The [43-station study](../delta_cross_site_20261231/README.md) confirmed event conductance observations at 17 missing meters, each on a named channel in both fields. Beldon Landing had no event sensor 100. It stays off.

## Decision

Collect observations and register future comparisons. Group the new CDEC streams, separating initial loads from warm stations. Long requests can span multiple HTTP pages. Keep the optional analysis off. No new gauge supplies a numerical input or a correction. Previous forecasts and comparison rules stay in place.

The existing [station catalog](../../../regions/sf-bay-delta/dsm2.toml) gives the assigned channel and distance from its upstream end in feet. The new `conductance_verification` table in [overlays.toml](../../../regions/sf-bay-delta/overlays.toml) gives DWR positions in longitude and latitude. Each check requires a single matching catalog entry, CDEC event conductance, a published EC field, one matching channel, correctly oriented endpoints, a valid distance along the channel, a projected position within 300 m of the meter and an actual reading in µS/cm within the issue's trailing scoring window. The farthest assignment is SSI at about 298 m. No relocation, inference of units or substitution of salinity is allowed. Existing station records take precedence. Only the Bay region opts in. The nine hydraulic geometry input files remain byte-identical. The opt-in table does not add map markers or change existing overlay station requests.

## Rehearsal

The four paths are the archived two-version forecast directory, the earlier SQLite store, the frozen initial CDEC snapshot directory and a writable scratch directory. Use a detached store with no pending writes. The command reads the source files and uses disposable copies for all database writes. The HTTP client replays earlier CDEC responses through the normal adapter including query construction, filtering and screening.

```sh
PYTHONPATH=python python tools/validation/delta_monitor_coverage_20261231/reproduce.py \
    "$CYCLE" "$PRIOR_STORE" "$INITIAL_CDEC_SNAPSHOT" "$SCRATCH"
PYTHONPATH=python python -m pytest -q python/tests/test_channel_verification.py
python tools/check_seams.py
```

The [test report](report.json) covers the 31 December 2026 01:15 UTC regional archive, with 00:15 Delta computations. The station snapshot ended at 05:00 and was collected by 05:14:19. The retrieval came too late for an original-issue forecast claim. The rehearsal made no public receipt and changed no historical score. The separate 06 UTC supplemental trial remains sealed.

| Technical check | DSM2 default | Sturgeon Delta |
| --- | ---: | ---: |
| Prior predictions verified unchanged | 9,169 | 5,841 |
| Additional forecast sites | 17 | 17 |
| Additional forecast rows per site | 99 | 99 |
| Additional forecast rows | 1,683 | 1,683 |
| Matched observations during the early interval | 65 | 65 |

The adapter accepted 1,994 prior readings. Both branches paired with exactly the same 65 observations. The default's prior count includes other reaches. Compare only the common Delta sites and matched times when measuring performance. The counts neither establish a forecast improvement nor establish that a measurement represents a whole cross-section.

See the [assignment receipt](../delta_cross_site_20261231/receipt.json) and [DWR position record](../delta_cross_site_20261231/metadata.json) for site provenance. Missing readings, depth differences and point-to-section differences remain sources of uncertainty. Evaluate future issues against their own archived inputs and observations as they mature.
