# How often is the ground actually visible to the satellite?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-coverage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The two remaining images added no usable ground. Earlier clear scenes show small patches of water but cannot establish what happened in November.

## Question

Can the two remaining scenes recover the cloud-obscured comparison, and what does the same sensor see seasonally?

## Method

Use all five in-window Sentinel-2 10SFH observations and the same footprint, validity and majority rules as the previous test. Count only the previously unused acquisitions as new support. Examine eight earlier seasonal observations from the shoreline study separately as a footprint plausibility check.

## Measured

Count pixels by known source and time, sufficiently visible cells and dominant water labels. Compare only in-window scenes with modeled volumes. Report earlier scenes by date with no assumption that the earlier and later hydrology were equal.

## Results

Neither 24 nor 29 November added a usable cell. Across five dates only 11 of 15,120 New Hope cell dates met the visibility rule.

Eight seasonal scenes in 2025 and 2026 covered 3,023 to 3,024 New Hope cells each. Between 3 and 21 per scene were majority water, with at most four reaching 90 percent water among usable pixels.

## Physics

The footprint is measurable on clear days. Those earlier patches warrant a drain or pond check at finer resolution.

## Prediction

No independent forecast skill comparison. No scorecard change.

## Decision

Seek same-date radar or field evidence for actual wetting and drying. Keep the satellite score unassigned.

## Limitations

The November 2026 issue is a retrospective diagnostic only. No protected periods or production data are used. Fixed terrain and synthetic forcing cannot demonstrate flood prediction skill.

The seasonal archive supplies spatial context only. It cannot replace same-event observations or identify the water source.

## Reproduction

Run satellite.py with both caches. Compare the additional scene IDs and keep the seasonal section separate.

The replay guide lists commands, inputs and source restrictions.

## Record history

- 2026-12-30 · Registered the question and checks before evaluating this candidate.
- 2026-12-30 · Completed the private controls and preserved the evidence and limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-coverage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-coverage-20261230.json)
