# Hourly rain changes Natomas runoff materially; later rain cannot alone close the river budget

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-lateral-rainfall-20261204.html) · Weather and runoff · 2026-12-04 · completed

The fixed experiment found a large storm-intensity effect: identical MRMS rainfall generated 62.8% more excess when applied hourly than when spread daily. Same-window new Natomas rain remains too small to supply the November transfer deficit under this observed product and delineation.

## Question

How much November water is independently supported by basin rainfall, infiltration assumptions and antecedent state, and how much remains unexplained?

## Method

Acquired primary DWR CVHS subbasin geometry and field metadata, retained raw bytes and hashes, and validated basin topology and equal-area geometry before integrating rain.

Integrated fractional-cell basin rainfall from public Stage IV daily and MRMS hourly archives. Compared native hourly intensity against exactly the same daily totals spread uniformly.

Used published initial-plus-constant losses as historical external parameters, with explicit dry/wet initial-state cases and a separate no-recovery antecedent sensitivity. No coefficient was fitted to Verona and its residual never generated a source.

Kept new-rainfall supply separate from unknown release of stored water and managed transfers. The plan was frozen before outcome analysis; the later metadata parsing correction retained the exact accumulation endpoints and all scientific cases.

## Measured

Planned: basin rainfall volume, rainfall support, independently parameterized runoff excess, initial-state sensitivity, temporal aggregation sensitivity and the remaining unexplained water volume.

## Results

All 26 Stage IV days and 216 MRMS hours have complete basin rain coverage; nine tests passed. Actual DWR polygon area is 812.403 km2, with the historical delineation difference retained.

November 18-23 MRMS rain totals 52.447 million m3. With published initial loss, excess increases from 15.269 million m3 under daily spreading to 24.854 million m3 hourly (+62.8%). With zero initial loss, excess increases from 22.992 to 36.075 million m3 (+56.9%). Rain totals and loss parameters are unchanged.

Stage IV and MRMS main-storm totals differ by only about 0.25%. Native hourly intensity is therefore a separate material effect. Later-event excess increases 19.3% and 68.7% under the two initial states.

November 20-December 1 new NCC rain allocation bounds of 14.221-30.502 million m3 are below the earlier 61.588 million m3 covered upper deficit. Even 100% runoff from the whole nominal window leaves 31.086 million m3 from other water, uncertainty or boundary errors. This is a generous supply screen, not an equal-mask ledger correction.

Full-November new rain is 63.139-66.888 million m3. Daily-spread generated excess is 21.028 million m3 with published initial loss or 28.751 million m3 with zero initial loss. The earlier covered deficit is 66.310 million m3.

Antecedent November 7-20 rain is 78.276-93.106 million m3. It supports investigating delayed storage, but does not measure current stored water or prove release. The no-recovery sensitivity matches the wet case and is not continuous soil-moisture validation.

Maximum event water closure error is 1.78e-15 mm. The successful run used 60.74 CPU seconds, 309.8 MiB peak memory and about 61 seconds wall time under one CPU, 8 GiB and a 20-minute limit. The normal worker was restored and weather timer remained active.

Two failed attempts are retained: missing GNU time in the wrapper, then an overly strict midnight assumption for the recent Stage IV scalar timestamp. Exact one-day filename/date, global 12Z endpoint, scalar units and same-date checks remain enforced. Independent review and wrong-date/end/unit tests preceded scoring.

## Physics

Real DWR subbasin geometry, independent historical loss parameters and complete observed rain support show a material intensity effect. The remaining water needs earlier storage, managed transfers, other boundaries or observation error; lower Natomas backwater requires two-way hydraulic accounting.

## Prediction

No independent canal outlet hydrograph or forecast skill was scored. More physically resolved rainfall changes generated excess substantially, but does not prove improved flow prediction. No model parameters or production settings were changed.

## Decision

Keep hourly precipitation as a material runoff-process input, then constrain independent outlet/backwater storage and managed transfers. Do not turn the unexplained Verona residual into an inflow or promote the historical loss parameters.

## Limitations

These are observed/revised rainfall diagnostics on already examined events, not as-issued forecasts or independent outlet validation.

Historical CVHS parameters and drainage geometry are not current measured land properties. Original S-graph ordinates remain unavailable; generated excess is not routed outlet flow.

Partial-day bounds address allocation only, not radar/gauge QPE error or basin delineation uncertainty. The whole-window rain versus covered deficit comparison deliberately favors rain and is not a matched flux subtraction.

Antecedent rain is not measured storage. Initial-and-constant losses do not recover through ET/drying; no-recovery memory is a sensitivity only.

Whole Wadsworth/Sutter rainfall remains excluded because drainage topology and overlap with measured BSL have not been independently resolved. No current outlet or pump hydrograph was invented.

## Reproduction

python tools/validation/lateral_runoff/prepare.py --geometry SOURCE/cvhs-18-features.geojson --metadata SOURCE/cvhs-18.json --stage-iv STAGE_IV_CACHE --mrms MRMS_CACHE --output NEW_PREPARED.json

python tools/validation/lateral_runoff/run.py NEW_PREPARED.json NEW_RESULTS.json

python -m pytest python/tests/test_lateral_runoff.py -q

Frozen plan SHA256 d3d436d22013a355bec41d18f19e6e21792a8cbaadcd682d9386ff82e0e73122; full result SHA256 2cb04f43ca30af513b3fbc60cf0e986c758463909c532179c480306931ce3257. Decompress prepared.json.gz to reproduce scoring offline.

## Record history

- 2026-12-04 · Running experiment record created during source discovery, before rainfall integration or runoff results. This is not a claim that the unfinished detailed plan was already preregistered.
- 2026-12-04 · Runnable plan frozen, source geometry archived, and tests/independent review completed before basin rainfall scores. Compute run remains pending.
- 2026-12-04 · Completed fixed-case compute run after independently reviewed metadata-schema correction, with failed attempts preserved. No loss parameters, windows or scientific cases changed; all positive and limiting findings published.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-lateral-rainfall-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-lateral-rainfall-20261204.json)
