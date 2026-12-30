# Preserve signed USGS field sections

A field crew can measure the main river and an overflow channel at the same clock time. One gauge and a time do not identify a cross section. The [Woodland finding](../../../docs/lab-notebook/entries/delta-flood-simultaneous-20261230.json) showed a large shift in fitted channel width when input order changed. A separate [area comparison](../../../docs/lab-notebook/entries/survey-visits-hydraulic-20261229.json) found that merging or excluding such samples could also worsen geometry estimates. This experiment addresses the record loss. It does not select a new fit.

## What is retained

* `Store.channel_components(source, site)` returns all distinct sections, ordered by UTC second and provider feature ID. Within a station, the provider feature keys one section. A field visit can span several surveys. Keep the visit ID, measurement number, name, offset in metres, offset direction, method, instrument, fractional UTC time and signed SI measurements. Zero is a measurement. Absent flow remains absent.
* `history=True` returns successive distinct dated records, including superseded values. The current reader chooses the newest provider modification clock in UTC, independent of arrival order. A repeat of the same feature and version is counted once. The archive preserves the represented fields, not full provider payloads. Fetch time means first storage of each represented revision. The adapter reports distinct incoming feature IDs, including features without discharge.
* Conflicting versions, incompatible field links, unorderable changes, missing feature IDs, bad units and invalid numeric measurements fail the refresh. An undated feature may replay unchanged. Fractional times have microsecond precision. Missing optional links remain unknown. The component API cannot invent a field total, a gauge height, a rating or position.
* Network paging completes before the store lock. One transaction updates the site's component archive and the calibration view. Features omitted from a later response remain in the archive. There is no automatic interpretation of omissions as retractions. A newer explicit null discharge remains auditable.
* `Store.ambiguous_channel_times(source, site)` reports whole-second clocks with multiple feature IDs. Distinct visits at one second are also flagged. A flag does not establish that the sections are parallel or that their areas can be added.

## Calibration and upgrades

Opening an old station database adds two empty tables and a time index. No time-only record can be expanded back into lost sections until a fresh response supplies them. On a component refresh the store saves existing time-only rows for those clocks before replacing any singleton. A single measured section still feeds the existing calibration API. A multi-feature time retains its earlier calibration and original fetch time, or remains absent if there was none. A later second arm undoes a projection created by a partial fetch, even after restart. An explicit calibration import through `put_channel_measurements` is still a deliberate time-keyed override. It is unsuitable for provider sections.

An upgraded station can therefore retain different **historical calibration** from a fresh one. Two stations seeded with opposite old orderings will retain those different baselines. Component records agree. Audit the flagged clocks before any independent recalibration. No old fit, operational store, issued forecast or held verification series was replaced.

## Reproduction

From the project root in the Python test environment, run the following with assertions enabled.

```bash
export PYTHONPATH="$PWD/python:$PYTHONPATH"
D=tools/validation/delta_flood_visits_20261230
python "$D/verify.py" | diff -u "$D/checks.json" -
python -m pytest -q -m 'not live' --tb=short python/tests/test_{usgs_components,usgs,store,fetch,virtual_fetch,river_operations_fetch,river_field_curves,river_handoffs,channel_measure,publish_cycle}.py
```

The replay uses the [pinned earlier adapter](../../../docs/lab-notebook/snapshots/survey-visits-record-20261229/python/fdmr_adapters/usgs.py) with the original timestamp-write contract and the revised adapter with the component store. The old adapter is hash-checked before loading. All requests in this comparison go to objects in memory. Shapes, signs, clocks and values are manufactured. The numbers of visits, components, simultaneous surveys and repeat sweeps follow the earlier Woodland diagnostic. Two opposing components deliberately stress sign handling. None of these synthetic magnitudes are estimates for Woodland.

The 72 cases cross 12 orderings, three starting states and two batching patterns. The first two orderings are forward and reverse. The others use fixed random seeds. Each case ends with a duplicated reverse fetch. Both older starting states preserve their original station values. The fresh store retains 62 ordinary times and seven ambiguity flags. All cases produce the same ordered 76 components. The [focused tests](../../../python/tests/test_usgs_components.py) separately exercise old SQLite files, restart, direct imports, rollback and offset-aware revisions.

The checks cover data integrity. Flow closure, field accuracy, observational uncertainty, hydraulic geometry and longer-range forecast error need independent evaluation. A component can be real and poorly located. A negative reading alone cannot establish reversal.
