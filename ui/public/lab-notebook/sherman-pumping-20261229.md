# Where does the volume transferred past Sherman Island go?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-pumping-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The two sides of the lake behave differently. The model sends water south through the eastern mouths while the western Broad Slough path carries net water north.

## Question

Field studies suggest asymmetric transfer from Sacramento to San Joaquin through the breached island, but the model may already resolve some of that transfer.

## Method

Trace signed volume from the saved faces and actual storage nodes for six cases. Work in SI units over complete common windows and compare mean, ebb and flood exchange separately at the Sherman and Threemile routes. Audit channel orientation, junction closure and stage change before attributing any difference to friction. Keep branch flows distinct from the shoreline water polygon.

## Measured

Require the local continuity identity and measured station support before inferring a flow deficit. Compare with historical direction as a diagnostic only. Do not use a past discharge ratio as a present-day calibration target.

## Results

Across six reconstructions, net delivery into the southern side arms totaled 4.9–9.0 m³/s. Transfer into the south end of the separate Broad Slough corridor was −42.4 to −27.0 m³/s. The western marsh crossing contributed 1.6–3.3 m³/s toward the east.

At Threemile Slough the model delivered 23.9–98.4 m³/s southward. Sherman’s eastern transfer was smaller in all six cases. A 1998 field study suggested a different ordering under the conditions of that study.

The largest absolute water balance difference across all ten channels was 0.84 m³ over a complete run. The projection used for labels changed at most 2.13 parts per million of summed absolute face volumes, with no direction changes.

## Physics

The signed volume accounting closes at the precision of the archive. Combining the eastern and western routes would conceal their opposing net flows.

## Prediction

Historical measurements in a different year cannot establish the amount of missing water today. Contemporary transit and discharge observations would be needed.

## Decision

Keep the signed ledger. Investigate the small northern connection and the allocation of storage before altering the channel network.

## Limitations

Broad Slough is a separate exchange corridor. An eastern mouth crossing does not imply that water reached the Antioch sensor. Each window includes partial tides.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-pumping-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-pumping-20261229.json)
