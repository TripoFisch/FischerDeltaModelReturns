# Did the model know the gates were broken?

Registered on 29 December 2026 UTC. A public DWR operations workbook and regional
documentation were consulted before this audit. Their existence and the outage
dates motivated this experiment. No current replay output for gate operations
was examined before registration.

## A practical test

A gate that fails shut removes a pathway for relatively fresh river water to
enter the marsh. A gate on tidal control can pass water for only part of each
tide. The other gates, flashboards and boat opening can still matter. Do not
scale the whole channel by one third or assume the channel is shut.

Read the DWR [gate operations catalogue](https://catalog.data.gov/dataset/suisun-marsh-salinity-control-gates-log)
and the [operations workbook](https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx)
as field records. Record only rows covering the six previously examined 2026
development cases, the last effective settings before each and the preceding
summer action. Preserve checked timestamps and source hashes. Search for an
explicit clock definition and independent gate or near-gate operating records.
Test both UTC−8 and daylight-aware Pacific local time for ambiguous clocks.
Never tune a field clock to salt error. If the record is silent, keep both as
a sensitivity and withhold a time-specific conclusion where they disagree.
Do not invent receipt times. Scheduled action, observed operation and
information available at issue are different things.

Inspect the existing solver topology, gauge map, active rule inputs and
matched snapshot coverage. Check radial device count, dimensions, location,
boundary role, sign, and whether all, part or none of the DWR record was
already incorporated. Report the number and duration of differing intervals,
when observable, independent of the measured conductivity. Locate the
Collinsville gauge and Montezuma stations and identify any duplicate support.
The comparison is against the existing Sturgeon guarded salinity research
replay. Preserve DSM2 reference values. This is an audit, with no prediction
score or change selected. Any new hypothesis or simulation requires a new
pre-registered page.

## Scope and stop rule

Use only the six previously used historical starts in 2026, August 19,
September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours and
November 19 at 12 UTC for 332 hours. Use the actual duration in the supplied
archive if shorter. Retain unknowns explicitly. Keep the protected reserve
sealed. Never infer a gate failure from downstream error. If support is absent,
stop that comparison and report what is missing. The predecessor study's
Bay–Delta input receipts and reproduction guide describe private raw
archives. Keep this work separate from operational model packages.
