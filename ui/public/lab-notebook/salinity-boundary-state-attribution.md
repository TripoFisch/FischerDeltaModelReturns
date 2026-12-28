# Separating salinity boundary, initial-state and tidal errors

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-boundary-state-attribution.html) · Delta salinity · 2026-12-04 · completed

The remaining salinity errors differ by region. Port Chicago has a large low mean and responds strongly to Martinez inflow EC. Interior stations retain starting-state influence into week two. Emmaton oscillates too strongly and too early, and neither tested source nor initial-state scaling fixes it. A uniform salinity correction is not supported.

## Question

Where do the remaining salinity errors occur, and can fixed changes in incoming Martinez EC or starting inventory materially affect them without fitting a correction to validation targets?

## Method

Retain all four reused cases and eight fixed stations. Decompose mean bias and centered error, evaluate a declared semidiurnal diagnostic, fixed day groups and common channel-flow sign regimes.

Compare the archived-HYDRO prescribed trace with the six existing own-water EC/kappa free/initialized traces on identical timestamps and observations.

Run fixed plus/minus 10% Martinez-boundary EC and plus/minus 10% origin-inventory pairs on the same own-water path. No target determines the perturbation, and no winning factor will be adopted as validation.

Require exact previous own-water hashes and EC-free trace parity, unchanged source/code/native hashes and numerical inventory gates before interpreting results. All harms and confounding between boundary and initial-state responses remain visible.

## Measured

Mean bias, centered RMSE, daily MAE, observed/model variability, semidiurnal amplitude and phase, shared support and all station/day/regime harms across 11 variants.

Fixed perturbation responses and persistence, boundary/initial response collinearity, explicit origin inventory additions and numerical residuals. The attempted MRZ ingestion comparison reports its missing support.

## Results

All four cases passed source, own-water, exact reference-parity and inventory gates. Port Chicago has a mean bias of approximately -2,178 to -2,906 uS/cm, while its M2-like timing is only 0.13–0.26 hours late and amplitude is 0.87–0.94 times observed.

Emmaton has 2.27–2.86 times the observed M2-like amplitude and oscillates 1.58–2.31 hours early. Across both source and state probes it remains 2.08–3.10 times observed and 1.57–2.33 hours early. Scalar salinity changes do not remove this timing/amplitude problem.

Boundary +10% reduces aggregate daily MAE from 827.922 to 691.417, 591.128 to 441.568, 610.151 to 496.731, and 523.133 to 398.279 uS/cm for Oct 3, Oct 18, Nov 2 and the storm. But only seven of 32 station-event MAEs improve and 25 worsen. The fixed interior group worsens in every case. November 2 relative error also worsens, from 23.059% to 23.150%. This is sensitivity, not a validated boundary correction.

Boundary -10% worsens all four absolute aggregates despite improving 24 of 32 station-event MAEs. Initial inventory -10% improves 24 station-event MAEs and worsens eight; its aggregate worsens in Oct 18 and the storm. Initial +10% improves six and worsens 26. Every branch, harm and unchanged day is retained in the complete results.

The week-two response to a 10% initial-state probe remains 33–77 uS/cm RMS at Bacon Island, 29–39 at Middle River and 18–36 at Prisoners Point. Their Martinez response is tiny over these intervals. Port Chicago instead remains strongly influenced by continuing boundary EC. This supports regional initialization research, not uniform scaling.

The frozen gauge database contains no MRZ series, so the planned boundary ingestion check has zero support in every case. This is an unavailable check, not successful agreement. Recover primary MRZ data and sensor representation before interpreting coastal error as an incorrect measured boundary value.

A separate arithmetic implementation reconstructed 352 station/variant error rows, 4,906 accepted daily model means, shared masks and aggregates, and 192 exact reference station series. Maximum score difference was zero and the largest recomputed normalized network residual was 1.678e-9. Each variant has 446 accepted station-days, with the same two Bacon Island storm-day coverage exclusions.

## Physics

The controlled numerical experiment is valid and source/state inventory changes are explicit. It establishes responses to specified probes, not a unique explanation of actual estuary errors. Mean bias, tidal distortion and long interior memory need different evidence. EC-volume remains a proxy, not kilograms of salt.

## Prediction

No correction is promoted. The aggregate benefit of increasing boundary EC conceals widespread local harms; these factors were probes rather than measured uncertainty. Operational 14-day forecast skill is not established.

## Decision

Verify compatible times, stations, geometry and inputs in the recovered raw DSM2 QUAL reference, then add a matched control. Recover primary MRZ observations and depth/time/unit metadata. Then audit Emmaton station representation and transport before testing independently constrained storage/mixing, and evaluate targeted initialization on prospective or genuinely untouched cases.

## Limitations

Archived and own-water paths have nearly the same large errors in the first three cases, but both use our transport. Geometry, transfer and history also differ: this is not a pure hydraulic-solver contrast or a DSM2 QUAL comparison. The original 11 MB QUAL output has been recovered and hashed, but its compatibility is not yet established and it has not been compared.

The 14-day semidiurnal fit is descriptive, not resolved tidal analysis or unique advective travel time. Weak oscillations receive no interpretable phase.

All cases are reused and conditional on known archived forcing, with latest-revised observations and incomplete quality screening. Fixed 10% probes are not a calibrated probabilistic ensemble.

No operational 14-day, dynamic soil-water, flooded-cell, layer or ocean re-entry validation is claimed.

## Reproduction

Use the fixed plan and run.py with frozen inputs, consistent-initialization references and the completed salinity-exchange archive, then score.py. Raw traces and immutable replay source remain under /srv/fdmr-compute/research/whole-system-20261204c/.

Replay signature: 6e4a54f6ab087c7c6235fde10cc03a170f43078c69afc5dfaac931652af614e8. Four cases used 524.151 CPU seconds and 1.212 GB peak memory within one CPU/8 GiB; scoring used 1.054 CPU seconds. Worker restored, weather collection remained active. No production model setting changed.

Follow-up raw QUAL reference, not used in these scores: reference-qual.dss, SHA256 0f9a29d1b8d36550eb7ac2bee583dc7019237a424d77c848dc619bca5b023e1c. Next compare only after record/station/geometry/input checks.

## Record history

- 2026-12-04 · Notebook opened during preparation, before the new diagnostic scores and paired sensitivity results.
- 2026-12-04 · Fixed four-case replay launched on compute with one CPU and 8 GiB. Running status verified; complete results await all parity, support and inventory gates.
- 2026-12-04 · Frozen replay launched on the compute server with one CPU and an 8 GiB limit. Results remain pending; reference-only decompositions are not intervention scores.
- 2026-12-04 · All declared cases and arithmetic gates completed. Added full gains/harms, unavailable MRZ check, separate physical/predictive verdicts and next independent-data controls. No factor selected for production.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-boundary-state-attribution.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-boundary-state-attribution.json)
