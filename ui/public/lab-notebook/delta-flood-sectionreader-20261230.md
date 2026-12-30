# Does the new reader retain Woodland's actual field sections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sectionreader-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The revised reader retained all 76 measured sections at Woodland through two orderings and overlapping pages. Every section kept its original link to a field survey.

## Question

Does the earlier manufactured result hold for real USGS development responses and the exact station visit links?

## Method

Read only the three existing channel and field caches. Compare raw signed SI values, station ID, offset, channel identity, measurement number and each field timestamp with the revised reader under forward, reverse and overlapping fetches.

## Measured

Require agreement with the raw 76 features, 66 linked visits, 69 station measurements, seven ambiguity flags, and empty attribution of parallel flows to unobserved sections.

## Results

The three stored responses supplied 66 visits, 69 distinct station readings and 76 channel sections. The 83-row overlapping replay included seven duplicate deliveries. It produced the same 76 records as both 76-row imports.

Every flow, velocity, width, area, channel name, survey number, field visit, timestamp and offset matched the source after unit conversion. The new store identified seven ambiguous clocks and admitted 62 single measurements to a fresh calibration table.

## Physics

Both physical paths remain available. A visit identifier and a clock can legitimately be shared by two different channels.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Retain the local reader repair. Do not recompute existing calibrations or add unqualified measurements together.

## Limitations

The real replay used the earlier development responses and a fresh disposable database. It cannot restore missing historical records without a source refresh. Upgrade, interruption and revision handling were tested separately with manufactured responses.

A flag identifies an ambiguous clock. It does not establish that water passed two parallel paths, that the sections coincide or that either is a reliable model cross section.

## Reproduction

Use the offline steps in tools/validation/delta_flood_sections_20261230/README.md. The replay requires the previously checked Woodland source responses and one-metre terrain cache. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before using the revised reader on the real response files.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sectionreader-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-sectionreader-20261230.json)
