# Which daily sturgeon habitat inputs would we get wrong?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-fish-inputs-20261228.html) · Biological sidecar and ecological modifiers · 2026-12-28 · completed

All four methods missed all 31 First Mallard and nine Second Mallard cases outside green sturgeon temperature and salinity bounds.

## Question

Do the rolling station predictions retain measured daily salinity bands and temperature flags used by the local sturgeon outlook?

## Method

On jointly supported days use observed and predicted daily means for each station. Apply the exact white sturgeon salinity bands and temperature bounds and green sturgeon temperature and salinity bounds in regions/sf-bay-delta/fishing.toml. Use 24-hour windows after each issue, not calendar-day production tiles. Count classes, missed days within bounds and false predictions within bounds, plus white-band disagreements. Report by lead and by station.

## Measured

Require both classes represented with five or more observed days each and both errors no worse than holding, with at least one improving, in each station and week before calling an improvement. No inference of occupancy, survey detections, catch or legal access. No model change.

## Results

All four methods missed all 31 First Mallard and nine Second Mallard cases outside green sturgeon temperature and salinity bounds.

The second week accounted for 28 misses. The white sturgeon checks saw only one observed class for each input.

## Physics

Daily means can cross a habitat boundary even when short oscillations are predicted.

## Prediction

These histories cannot validate habitat classifications.

## Decision

Keep habitat rules unchanged and examine the temperature errors separately.

## Limitations

Overlapping development starts lack historical receipt evidence. Neither the solver nor DSM2 has a matching set of forecasts for these starts.

Repeated target dates count once per lead. No evidence of fish presence or catch.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Keep habitat rules unchanged and examine the temperature errors separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-fish-inputs-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-fish-inputs-20261228.json)
