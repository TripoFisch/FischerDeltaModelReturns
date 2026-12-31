# Which parts of the watershed really have fourteen days of usable water fields?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-support-20261231.html) · Watershed support · 2026-12-31 · completed

Both versions carry all nineteen primary flows across the 14-day window. Eight rivers lack temperature forecasts, the Bay has only 22 hours of separate surface and bed velocities, and the Sturgeon version inherits the reference canal fields.

## Question

Does the issued native view carry usable water through every river, junction, canal, Bay and coastal cell? Which named fields, forecast intervals or parcel transfers depend on a different run or lack support?

## Method

Use the immutable published 01:15 UTC issue of 31 December 2026 only, preserving both versions, their native clocks and source identifiers. Anchor the 14-day window at the issue and report future intervals actually supported. Record slots, layers, sample times, nonfinite values, complete columns and temporal gaps. Separate fields never advertised from incomplete series. Identify explicit extensions, held values and supplied horizons where evidence permits.

Check declared handoffs against a graph that includes every river, the Delta, the canal branches and the paired Bay and ocean edges. Confirm which paths reach the Bay and which lead to sinks. Test geometry and transport separately. Do not treat a dry slot, an omitted quality field or a closed link as a zero reading.

Use independent reads from the Rust field decoder for representative first and last time slices. For river routing, compare discharge with wetted area times velocity at the same cells where physically defined. For the two-dimensional mesh, distinguish coverage of depth-mean flow, sigma-layer profiles and direct wind. Where possible check a physically appropriate internal relation separately from finite-value counts.

Check code and issue metadata to establish which flow and quality run actually drives each canal. If that source is shared, quantify any difference between the two canal payloads. A source label by itself cannot prove contamination or establish independence. Record untestable claims and confine any design recommendation to the lab notebook.

## Measured

Reach and field coverage, exact clock support, connected and isolated routes, origin of carriers, station or slot availability, numerical identity and physical consistency. No prospective accuracy inference.

## Results

Registered using only the previously documented manifest, advertised field families and provider labels. No values in the registered study have been evaluated.

Each branch has 15 routed rivers leading to the coastal mesh, 18 declared transfers, 25 supported Delta cuts, 66 common mesh edges and four canal intakes. The hour and quarter-hour schedules have 336 and 1,344 future knots respectively. The issue was assembled later than the regional clock, so this support test is separate from forecast eligibility.

At 1,295 river cells the largest reach-level discrepancy between flow and cross-sectional area times velocity was below 0.002 percent in relative RMS. Bear, Cache, Cosumnes, Merced, Mokelumne, Putah, Yolo and Yuba lack temperature files. Pool-specific fields cover 3,109 storage slots in Sturgeon, leaving junction concentrations unreported as expected.

Depth-mean Bay and coastal flows are complete. The Bay has 22 surface and bed velocity hours and 44 wind hours. Its calculated water depth was nonpositive at two node-times. The coastal three-layer salt and temperature and both wind components repeat over 287 samples, including the last source value.

All 45 canal day files touching the forecast were byte-identical between the two versions, despite completely different Delta field payloads. The network driver supplied the default intake source and the version publisher copied its canals.

## Physics

A passable connection, conservation of the flux through it and measured skill are separate claims. An intact file can contain a dry channel, an empty layer, an unreported variable or a value inherited from another model. A parcel handed across a boundary does not establish that two models agreed on the water transport.

## Prediction

The archived study should identify the same 19 reaches and 18 declared connections in both versions. The recorded Bay and ocean sources end early in the 14-day window. A reference run is named for the canals even in the Sturgeon branch. Determine the actual calculation before interpreting the label.

## Decision

Keep the native field interface. Track the surface velocity, temperature, atmospheric and salinity gaps separately. Require a direct two-source canal reconstruction before treating the alternate branch as fully independent.

## Limitations

One archived research cycle cannot establish the availability or performance of a different live issue. Any observed mismatch needs investigation of clock, units and physical support before a solver change.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Replay this archived issue using the study commands and a new private output. Keep the reference, alternate, and any scratch activation records separate.

## Record history

- 2026-12-31 · Recorded field support, routing and source-attribution questions before numerical audit.
- 2026-12-31 · Completed the isolated checks on the archived issue. No publication, prior score revision or forecast accuracy claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-support-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-support-20261231.json)
