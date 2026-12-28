# Does the river level or the conversion from level to flow account for the Sutter tide error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-hydraulic-gain-20261227.html) · River budgets and transport · 2026-12-27 · completed

The Sutter flow tide was 5.26 and 4.71 times the measured amplitude in Sturgeon. At Steamboat the factors were 1.08 and 0.98.

## Question

Do Sturgeon and DSM2 reproduce the observed rise and fall of the water even when the predicted discharge tide is too large?

## Method

Use sensor-confirmed stage and discharge for each model and each site on common timestamps. Measure stage RMS after removing each mean, semidiurnal stage and flow amplitudes, their timing, flow amplitude per metre of local stage and seasonal differences between the two periods. Compare the measured and modelled oscillating Sutter minus Steamboat stage only when both archives contain simultaneous paired stages. If target water stages or datum offsets cannot be confirmed, mark the unsupported comparison missing.

## Measured

Treat a flow amplitude ratio above two accompanied by a stage amplitude within 20 percent of observed and a phase error within one hour at that site in both periods as a reason for a future branch-response study. Treat strong level errors or missing support separately. A diagnostic difference alone does not support a hydraulic change.

## Results

The Sutter flow tide was 5.26 and 4.71 times the measured amplitude in Sturgeon. At Steamboat the factors were 1.08 and 0.98.

The two measured stage tides had similar amplitude. The Sutter flow peaked 1.81 and 1.41 hours early in Sturgeon. No simulated stage series at either site was available in the paired trial file.

## Physics

Similar measured level amplitudes can accompany very different velocity responses.

## Prediction

Missing modelled levels prevent the planned hydraulic attribution.

## Decision

Recover stage on the same solver clock before changing branch resistance.

## Limitations

The short tide fits combine nearby frequencies. Velocity and discharge may share information. There are no paired model levels at these gauges in the trial archive. No issued forecast was tested.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Recover stage on the same solver clock before changing branch resistance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-hydraulic-gain-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-hydraulic-gain-20261227.json)
