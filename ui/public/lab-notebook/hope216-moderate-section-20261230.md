# Can direct cross sections rescue the apparently dry canal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-section-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The integrated cross section improved measured flowing area but missed the competing width curve. The dry floodplain control needs independent low-channel information.

## Question

Can a survey-based width and area curve preserve a wet low channel under a mapped flat shelf while satisfying dA/dh equals width?

## Method

Separate days with exactly zero connected control volume in the earlier budget. A dry volume gives an interval of equivalent stages, so report errors for positive-volume days and dry support separately. Check positive-flow days and missing wet area under the dry state.

Use only positive single-channel field measurements with a known offset at most 100 m from the gauge. Separate closer and farther locations. Keep all survey components intact. Train entirely before 2020. Count repeated sweeps as one visit for error aggregation. Test on 2020 to 2023 visits available in the previously opened archive. Require at least six training visits and six later visits over two years per comparison. No transfer between channel sites.

Fit a flat-bed rectangular channel using median measured width and equivalent bed. Also compare separate monotone width and area curves. For the constrained alternative place horizontal strips activated at earlier median stages and at the point estimates of bed elevation inferred from depth. Fit non-negative strip widths jointly against measured top width and area with squared errors normalized by earlier median dimensions. Evaluate width as cumulative strip width and wetted area as its exact depth integral. Each training visit counts once. Test numerical volume inversion per unit channel length, order and vertical origin, exact level crossings and dry support.

Stress by omitting poor quality controls and using all known-offset single sections. For each method report relative absolute errors, gain after dropping best visit, sign of bias and clipping beyond the measured training stages. Repeat the new channel area check on the 19 dry controls without claiming a measured volume.

## Measured

Require lower visit-weighted absolute error in both area and width than the independent monotone and rectangular alternatives, persisting without the best improvement, and no worse than 20 percent relative error in either dimension to support an unqualified independent channel candidate. Report supported and unsupported later visits.

## Results

All 19 zero-volume controls coincided with positive reported flow. They missed 6,745 water observations. On the 20 cases with positive volume the bounded alternative shifted stages by at most 8.1 cm, yet still failed the storage check.

The near-gauge training sample had 27 earlier positive visits and the later sample 24, including one outside the earlier height range. Mean area errors were 15.33 square metres for a rectangle, 14.78 for independent monotone estimates and 14.07 for integrated strips.

Width errors were 4.52, 3.24 and 3.48 m respectively. The integrated alternative supported positive area on all 19 otherwise dry dates. Only one later near-gauge observation was fair or better.

## Physics

An active narrow channel can carry water before a flat field floods. The derivative of area with respect to stage constrains its top width between bank transitions.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the integrated section for research. Do not assume a constant longitudinal channel shape. Seek better direct width and bed checks.

## Limitations

This is a section per metre, not a longitudinal survey or a floodplain storage budget. Gauge heights and surveyed sections can differ in location or time and the same wetland can be connected to other water sources. Field records were already used for descriptive geometry, so performance is diagnostic.

The later field measurements were already used for descriptive geometry. Survey location and method changed. Area per metre is not a measured total storage volume.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:47:30.910848+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-section-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-section-20261230.json)
