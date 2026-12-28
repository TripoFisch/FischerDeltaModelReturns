# Testing connected Sutter storage against gauges and real radar extent

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-connected-storage-20261204.html) · Sacramento water budget and floodplain observations · 2026-12-04 · completed

A convenient whole-floodplain storage assumption nearly closes November mathematically, but gauges and newly acquired radar do not establish it. We fixed a real satellite-classification defect and retained the unresolved water budget.

## Question

Can independently mapped bypass area, measured stages and observed inundation explain the missing Sacramento water without fitting a source to the residual?

## Method

Freeze fractions 0, 1, 10, 25, 50 and 100 percent before new geometry-dependent calculations. Prior residuals and point-stage changes were already known. Preserve all five original budget masks and old mainstem-width alternatives.

Assign geographic nearest-gauge sectors independently of residuals. Require every gauge on the complete original mask before any regional sum. Compare temporal gauge behavior on separately disclosed paired support.

Acquire all latest-processing NASA S1 granules from the fixed November 1–December 2 catalogue. The original 48-tile cap stopped acquisition; a resource-only 96-tile amendment allowed all 76 records before any pixel outcomes were inspected.

Preserve original WTR classes and provenance. Class 1 is open water; class 3 is inundated vegetation. Exclude conflicting overlaps and masked pixels. Measure every acquisition group on the independent footprint with raster-edge bands.

## Measured

Original mask coverage, footprint/geodesic area, gauge partition, stage completeness, paired temporal changes and conditional residuals including harms.

All 76 raw granules, 17 acquisition groups, open water/inundated vegetation/nonwater/unknown areas, conflicting overlaps, source hashes, failed gate, CPU/RAM and weather continuity.

## Results

November transfer: the old median-mainstem remainder is 50.982071 Mm³. Applying the entire footprint to SB2 drawdown yields 50.530540 Mm³ hypothetical release. This coincidence does not identify the real source. At the fixed 10 percent area case, the residual remains −51.862 m³/s versus −57.568 without bypass storage.

The entire-footprint case worsens April storm residual −44.404→−92.930 m³/s and pulse +0.866→−18.529. All old-width cases and harms remain recorded; the lower reach is unchanged.

All five regional sums fail complete original-stage-support gates. On 245.5 common November-transfer hours, SB2−SB3 cumulative stage changes differ −0.691896 m. One uniform bypass water level is not established.

Corrected positive radar water classification is 3.5703–8.5590 km²; inundated vegetation contributes 0.3924–1.4526 km². The much smaller positive extent does not establish full-footprint inundation. Class 0 masking prevents a strict true-dry or storage upper bound.

Old binary tiles, cached summaries and historical flood mosaics cannot silently reuse the wrong classes. 21 focused tests passed. Storage and area calculations used 0.387 and 0.732 CPU seconds, below 76 MB peak; acquisition used 5.277 CPU seconds and 80.5 MB peak.

## Physics

The historical DWR footprint is 77.4685 km². Fixed storage fractions constrain conditional capacity only. Different gauge dynamics and missing original support prevent a coherent regional storage estimate. Correct S1 classes 1 and 3 recover inundated vegetation, while class 0 remains ambiguous as true dry ground.

## Prediction

No model or forecast score improved in this tranche. The whole-footprint proxy almost closes November but worsens April storm and pulse budgets; it is not adopted. Correct satellite semantics are useful physics evidence, with forecast benefit still untested.

## Decision

Keep corrected satellite classification and safe cache migration. Do not insert the convenient 50.53 Mm³ release. Obtain datum-tied connected geometry and managed gate/drain histories; retain missing canal observations and unknown laterals.

## Limitations

Reused known events and observed-future inputs: physical diagnosis only, not independent forecast validation.

Historical mapped footprint, geographic partition and old mainstem tangent widths are assumptions, not surveyed connected storage. Absolute gauge datum ties remain unresolved; missing readings are not zero.

SAR class 0 can include land-cover masking. Sparse positive extent does not establish dry ground, water depth, hydraulic connection or whole-event storage. Raster-edge bands exclude classification error.

Acquisition groups span up to one hour. Conflicting classes stay unknown. The first retrieved scene is November 5; no November 1 scene was fabricated.

Managed withdrawals, drainage returns and other lateral terms remain unresolved. Releases already measured at upstream boundaries and BSL catchments are not double-counted.

## Reproduction

Run the frozen storage harness on archived attribution/CDEC inputs and DWR geometry, and satellite_area.py on the complete raw cache/catalogue. README provides commands and actual compute paths.

Every public asset is below 8 MB. Both acquisition attempts and the resource-only amendment are retained. Source archives preserve exact executed bytes, including before later cache-error handling.

No deployment or push by this lane. The coordinator retains the official release workflow.

A fresh extraction of public archives reproduced all 17 satellite-group dictionaries exactly; 1,238 packaging/result checks passed, without network access or credentials.

## Record history

- 2026-12-04 · Opened before geometry-dependent capacity calculations. Prior residuals and point-stage totals were already known; no invented independent holdout.
- 2026-12-04 · Completed fixed storage alternatives and all 76-granule satellite test. Retained original 48-tile acquisition gate and pre-pixel96-tile resource amendment. Fixed S1 semantics and rejected stale cache/mosaics. Separate agent reviewed formulas, masks, classifications and interpretation.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-connected-storage-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-connected-storage-20261204.json)
