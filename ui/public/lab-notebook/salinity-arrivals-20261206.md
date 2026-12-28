# Same salinity forecast, more observations and a changed ranking

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-arrivals-20261206.html) · Delta salinity · 2026-12-06 · running

All six scheduled T06–T11 captures completed, expanding supplemental common support from 39 to 223 pairs on unchanged predictions. All fixed-support, revision and harm panels remain; original baselines are a separate 27-pair ANH comparison.

## Question

Which forecast comparisons remain true on fixed earlier support, and how do later observations change the evidence?

## Method

Freeze the selection rule before new-score inspection: retain every completed installed scheduled T06 through T11 vintage, compare each with fixed T05 and its preceding completed scheduled vintage, and exclude T12.

Copy completed public observation captures read-only from compute; retain actual request/receipt times, flags, revisions, complete-member hashes and exact installed source. Do not trigger a provider request or change the operational timer.

Use unchanged free, once-initialized and native-cadence arrays, separately against the original stored and supplemental pre-origin baseline captures. All six predictors share the same exact mask within each comparison.

Reconstruct raw-observation QA, every station/lead panel, fixed/intersection/lost/added support, all harms and ordered MAE support/revision attribution using the unchanged independent scalar audits.

## Measured

Forecast origin is fixed at December 6, 03:00 UTC. All scheduled T06–T11 captures completed. Supplemental pair counts are 63, 95, 123, 172, 197, 223; separate original ANH counts are 8, 11, 15, 20, 23, 27.

At T11, accepted target times span 03:15–10:45 UTC across all eight stations, with 88 western and 135 interior pairs. Original-baseline support is ANH only, ending at 10:30 UTC.

The T06-T08 raw snapshot was retained at 08:22:20-21 UTC and its source/input batch frozen at 08:23:36 UTC, before the independent audit at 08:24:27-28 UTC. The actual timer remains pinned to main 0947a50229c36e3c7305c8599eb53cc81212a7bb.

At 08:50 UTC the remote systemwide timer was enabled and active on bay-model; T04 through T08 had valid completion manifests and no retained failed or interrupted attempts. All frozen input hashes matched. The service remains independent of the laptop and chat.

The T09 raw snapshot was retained at 09:05:33 UTC and its source/input batch frozen at 09:05:41 UTC before the independent compute audit. The installed timer, QA version and physical arrays remain unchanged.

T10 completed on the installed timer at 10:05 UTC. Its raw snapshot and source/input freeze were retained before independent audit; the installed QA and all prediction and baseline bytes remain unchanged.

Final read-only inspection at 2026-12-06T11:05:39.585691+00:00 confirms the enabled persistent timer on bay-model, unchanged source/input hashes, and no retained failed or interrupted T06–T11 attempt. Its operation is independent of the laptop/chat.

Two original audit attempts failed at numerical-tie harm membership. Both are retained. The separately versioned final auditors preserve all producer rows and scoring rules, explicitly recording the nine original-cohort +2.2737367544323206e-13 versus zero summation ties.

## Results

T11 supplemental MAE in µS/cm: free 441.50, once initialized 472.37, native cadence 486.14, persistence 913.71, 24-hour repeat 229.75, and 25-hour mean 837.34.

Initialization and native cadence have MAE differences of +30.87 and +44.64 µS/cm relative to free; positive differences are harms. The predictions are unchanged, so changes between captures reflect support/revision effects, not model improvement.

The original-baseline cohort remains separate: 27 ANH pairs, repeat MAE 182.52 µS/cm, free 867.23, initialized 995.18 and native 867.23. It has no western comparison.

All 198 panels per cohort and every 108 original / 339 supplemental overlapping harm are retained. Full-array hashes prove free and native are distinct; scored coincidences are recorded explicitly.

Six full-capture audits and 11 comparison audits pass 245,831 scalar checks, maximum discrepancy 2.91e-11. All six predeclared hours completed; T12 is excluded.

Against T05, supplemental support retains 39 pairs, loses 0, has 0 accepted-value revisions and adds 184. The report separates delayed readings, newly elapsed times and newly represented sites for both baseline cohorts.

Against T10, supplemental support retains 197 pairs, loses 0, has 0 accepted-value revisions and adds 26. The report separates delayed readings, newly elapsed times and newly represented sites for both baseline cohorts.

## Physics

The physical predictions, initial states, station operators and boundary forecasts are frozen. Later observations are verification targets only, never new model inputs.

## Prediction

The expanded sample reverses the earlier initialization ordering, while fixed earlier scores remain unchanged. A few hours of correlated station/time pairs do not establish general forecast skill.

## Decision

Close this predeclared T06–T11 comparison with every vintage and harm retained. Keep the existing finite timer collecting actual later observations; do not refit, promote or extend the frozen forecast. Review later captures separately.

## Limitations

At T11 only 32 target times are elapsed; 1,236 remain pending. Of 256 elapsed station/time opportunities, 223 are accepted. Day 2 onward and all daily means remain unavailable; storm classification remains unfrozen.

The final 19 hours of the requested 14-day horizon are absent. A read-only trace identifies the Delta driver's run end measured from PST midnight as the archived carrier limit; it does not establish a hard agency-forecast horizon.

The original and supplemental baselines use distinct pre-origin captures and supports. Panel/harm counts overlap across stations and leads, and observations are correlated.

T06 through T11 are all complete, with no failed or omitted scheduled vintage in this round. T12 and every later timer capture are explicitly outside this comparison.

Scheduled capture continues only while the remote compute server and provider are available. The finite timer ends December 21 at 07:05 UTC, and the code refuses network requests at 08:00 UTC. Public notebook publication is separately reviewed.

## Reproduction

Run python tools/validation/salinity_verification_arrivals/reproduce_final.py for the complete offline audit; original reproduce.py remains the unchanged T06–T10 replay.

Use each immutable batch freeze and run_batch.py to regenerate comparison outputs in a new directory; existing results refuse overwrite. No network is needed.

Download reproduction-T11.tar.gz, reproduction-T11.json and download_reproduce_final.py from the evidence links. Run python download_reproduce_final.py --archive reproduction-T11.tar.gz --receipt reproduction-T11.json --out reconstructed in a new folder. This verifies 274 reconstructed files and 245,831 checks without checkout data or network; see FINAL-REPRODUCTION.md. Earlier bundles and entrypoints remain separate.

## Record history

- 2026-12-06 · Protocol frozen before new-score inspection; T06-T08 actual scheduled vintages retained and audited. Later predeclared vintages append new evidence. A separate review note clarifies target times versus the single origin and traces the 19-hour carrier window.
- 2026-12-06 · Appended the actual T09 scheduled capture and two predeclared comparisons. Delayed PPT readings add a station; all previously accepted observations remain unchanged. Earlier package bytes and the initial T08 notebook draft are preserved.
- 2026-12-06 · Appended the actual T10 scheduled capture and comparisons with fixed T05 and previous T09. The 25 additional pairs change the evaluated support; all previously accepted values and prediction bytes remain unchanged.
- 2026-12-06 · Closed the six-hour predeclared arrivals round with actual T11 observations, fixed-T05 and previous-T10 comparisons, every scheduled status and a fresh remote timer inspection. Earlier evidence and forecasts remain unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-arrivals-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-arrivals-20261206.json)
