# What does the public Delta layer actually compute?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-publication-20261226.html) · Forecast verification · 2026-12-26 · completed

The Delta reach carries upstream and downstream discharge, area and stage. Separate quality files carry conductivity and salinity. DSM2 still supplies startup and shared boundaries.

## Question

Can the Sturgeon solution be published with water level and flow without silently switching to the DSM2 comparison?

## Method

Trace the output selection and field tests in fe97c25f. Distinguish the published solution from warm-up water, shared inputs and the comparator. Check the available hydraulic and quality fields.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

The Delta reach carries upstream and downstream discharge, area and stage. Separate quality files carry conductivity and salinity. DSM2 still supplies startup and shared boundaries.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

The public selection was a requested rollout. Keep the Sturgeon display clearly identified and the competitor as a separate reference. No competitive win can be inferred from that selection.

## Limitations

This retrospective entry cannot supply an advance selection protocol for the rollout. Missing coverage and model skill require separate tests.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-publication-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-publication-20261226.json)
