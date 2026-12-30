# Does observing water at the mapped distance help each thermometer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-sectiontide-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The mapped section altered the predicted water at some gauges but did little to resolve the timing of the missed launches.

## Question

Could a thermometer see a sustained inlet-to-outlet gradient that is lost when averaging a long reach?

## Method

Use the actual earlier survey or station projection in each instrument record. Evaluate water from the neighboring transport cells at that mapped hydraulic distance, separately from the existing volume average. Hydraulic depth remains the channel mean and the mapped sensor elevation and cross-channel mixing are uncertain.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The absolute difference between section and channel temperature averaged about 0.225°C at GZL and 0.107°C at Second Mallard, but below 0.001°C at Bacon Island.

Using the local section for both temperature and exchange reduced error at the ten sites from 0.7227°C to 0.7211°C. At the six earlier locations it rose from 0.5310°C to 0.5313°C. Neither the section alone nor changing the exchange alone passed all criteria.

## Physics

Longitudinal gradients can affect local samples. This comparison cannot measure sensor depth, bank placement or a sheltered cove.

## Prediction

The ten locations still beat water and holding together on four of seven launches. The mapped position did not solve the main regional errors.

## Decision

Keep the longitudinal evidence for siting diagnostics. Reject a general replacement of the established observation method.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_sectiontide.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:55:14.712492+00:00.
- 2026-12-30 · Keep the longitudinal evidence for siting diagnostics. Reject a general replacement of the established observation method. Recorded at 2026-12-30T17:59:36.965907+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-sectiontide-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-sectiontide-20261230.json)
