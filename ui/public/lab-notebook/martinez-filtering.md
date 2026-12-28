# Martinez cadence: a modest gain, with local harms retained

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-filtering.html) · Delta salinity · 2026-12-04 · completed

Native 15-minute Martinez data with the fixed gap-aware screen reduced aggregate daily-mean error by 0.51Ã¢â‚¬â€œ2.11% in all four reused cases. Gains were concentrated near Port Chicago: 13 of 32 station-event errors improved and 19 worsened slightly. Emmaton's excessive, early tidal swing remained. No production adapter or deployment changed.

## Question

Does preserving native Martinez observation cadence and making spike rejection gap-aware improve salinity, while separating filter effects from unresolved ingestion history?

## Method

Freeze the same four reused windows and eight stations before new scores. Keep exactly the same initial state and hydraulics; change only incoming Martinez EC after each origin.

Compared the old boundary, a reconstruction of its hourly filter, hourly range-only primary data, native 15-minute data with a gap-aware inherited 500 uS/cm spike rule, and native 15-minute range-only data. The threshold was inherited, not validated or fitted to target scores.

Preserved primary flags, missing values, timestamps and every QC/fill decision. All retrieved flags were blank, which is not independent QA approval. The range-only branches retained suspects as diagnostics. Native instantaneous values were held on the five-minute solver clock.

Kept the existing six-hour interpolation rule and longer-gap carry-forward, recording every filled slot and age. Historical neighbor screening can use a later reading; this was not a zero-latency real-time test.

Retained the November processing-history uncertainty, exact source and state parity, incoming EC-volume accounting and every station/regional harm. Warm-state changes were outside this experiment.

## Measured

Shared-mask daily and quarter-hour errors, mean bias, centered error, semidiurnal amplitude and phase, all regional and station harms, and the old-versus-rebuilt history contrast.

Individual quality decisions and fill support; Martinez incoming/outgoing water and conductance-volume; source, origin-state, native and model hashes; inventory closure.

## Results

Aggregate daily-mean MAE, frozen to native gap-aware, was 827.922 to 823.715; 591.128 to 581.996; 610.151 to 598.773; and 523.133 to 512.118 uS/cm. Three of four changes met the fixed material threshold of at least 1 uS/cm and 1%; the first was smaller.

Only 13 of 32 station-event MAEs improved; 19 worsened. None of those harms reached the declared material threshold, but interior aggregate error worsened in three of four cases. Across 446 accepted station-days, 157 improved, 254 worsened and 35 tied. The first October relative daily error also worsened slightly.

Removing the hourly filter alone materially harmed the October 3 and storm aggregate errors. With identical range-only checks, preserving 15-minute cadence reduced aggregate MAE by 16.55, 15.28, 19.04 and 22.34 uS/cm compared with hourly sampling, while retaining local harms. The 15-minute range-only diagnostic caused one material station-event harm versus frozen: Antioch on October 18, +7.002 uS/cm (+1.52%).

The rebuilt hourly branch reproduced October aggregate scores to about 0.000003 uS/cm. Its November improvements of 1.538 and 3.567 uS/cm remain a processing/revision-history bracket; the prior 57 unexplained common-support hourly differences were not resolved or relabelled as a filtering effect.

Native gap-aware had lower absolute aggregate MAE than the archived raw QUAL reference in three cases, but QUAL retained the old Martinez boundary. This was a different-forcing whole-path comparison, not an equal-input solver victory. Relative error remained worse than raw QUAL in all four cases. The preceding 25-hour mean and previous-day-repeat baselines still beat every new branch in the first three cases on their own shared panel; models won in the storm.

Emmaton semidiurnal amplitude remained about 2.27Ã¢â‚¬â€œ2.86 times observed and its peaks about 1.58Ã¢â‚¬â€œ2.31 hours early. Its centered RMSE worsened slightly in three cases. Port Chicago centered RMSE worsened in October 18 despite improved daily mean, so the tidal harms are retained.

All four frozen controls matched previous trajectories exactly; all branches shared unchanged origin states and water. Maximum inventory residual normalized by initial inventory plus gross in/out was 1.645e-9 (absolute maximum 474,393.359 EC*m3; at most 4.550e-8 of initial inventory). Incoming EC-volume rose 1.75Ã¢â‚¬â€œ2.52% with the candidate; independent input reconstruction matched transport counters to at most 4.156e-14 normalized. Nine focused native tests passed. The bounded job used 533.112 CPU seconds and journal-rounded 1.1G peak memory; worker and weather were verified active afterward.

An independent NumPy audit passed 27,428 checks covering 544 station/branch panels, 7,582 daily branch rows, 204 aggregate/region panels and 20 budgets, with zero unexplained discrepancies. It uses no research scoring functions. The water-only diagnostic sums float32 flow; comparison with float64 sums differs by at most 8.628e-8 relative, accepted under an explicit rounding tolerance. The stricter EC-volume checks still pass and no trajectory or score changed.

## Physics

Native cadence changes the flow-weighted entering conductivity while exact initial-state, water and transport accounting checks pass. This supports a measured forcing effect, not independent validity of every retained observation. EC-volume remains a proxy, not kilograms of salt; the inherited 500 uS/cm criterion still needs local scientific QA justification.

## Prediction

The cadence candidate offers a modest conditional aggregate gain concentrated near Port Chicago, with smaller harms elsewhere and unresolved Emmaton timing/amplitude error. The fixed reporting gate passed, but permits small harms and does not certify measurement QA. Four reused, known-forcing cases cannot establish as-issued or operational 14-day skill.

## Decision

Retain the native-cadence, gap-aware branch for prospective research; reject blanket removal of the hourly screen. Establish independent QA, latency and stale-data rules before any operational adoption. Proceed with the separately frozen Emmaton numerical comparison, keeping the boundary change separate so each effect remains identifiable.

## Limitations

The 500 uS/cm threshold is inherited rather than independently calibrated. This is not QARTOD compliance or independent sensor QA approval; the next-neighbor rule is retrospective and the unchanged fill policy can carry values beyond six hours.

November has 57 previously unresolved common-support hourly differences. The frozen-versus-rebuilt contrast brackets ingestion/revision history and must not be called a pure filtering effect.

All branches share the old-source origin state; any longer warm-state sensitivity needs its own declaration. Historical depth-averaged geometry, known future forcing and revised observations remain.

Model-only and causal-baseline panels have different common supports and cannot be directly paired. The same two Bacon Island storm days lack the required 48 common quarter-hours and remain excluded; no candidate missing values censor observations.

The broad-promise gate uses aggregate direction and allows smaller local harms. Even the rebuilt hourly history control passes because tiny October roundoff counts toward direction; a pass alone is not material improvement or production acceptance.

Reported water-only exchange totals retain their original float32 accumulation precision. Future code should accumulate these diagnostic sums in float64; this record preserves the executed source and original results.

## Reproduction

Run martinez_filtering/run.py and score.py with the frozen input closure, consistent own-water references, matched-reference archive and primary CDEC cache; exact commands are in README.md. Use one CPU/8 GiB with a 30-minute start timeout, preserving weather and restoring the worker.

The plan and notebook opened before new scores. Declaration signature: 3e26693bb1dd1d7b8b4d6928fc65692290a10940153c8fb193c7abd103121388. Frozen source archive SHA256: 907338c163d4c165dbc2c0ced4ff3a23980ba3ca9ba27a1115d28ec918567431. Source is baseline b0f8f6534899b89f166c0e2260b6be4eb5fc0246 plus the frozen new lane; the baseline commit alone is not the executed source.

The evidence archive retains all five-minute boundary/flow arrays, quarter-hour station traces, every raw QA/fill decision, exact masks, full daily/regional/tidal scores, receipts, job and log. No winning threshold search or warmed-state rerun was performed.

The independent audit source and receipt are included in the evidence. Extract the original case artifacts into a directory named martinez-filtering, place audit_martinez.py in its parent directory, and run it with NumPy available.

## Record history

- 2026-12-04 · Plan approved by coordinator and frozen during preparation before new model scores. No production adapter or deployment changed.
- 2026-12-04 · All four cases and fixed physical/provenance gates completed successfully. Recorded aggregate gains and every station, regional and tidal harm. Native cadence retained as a research candidate; no production promotion or deployment.
- 2026-12-04 · Independent arithmetic, masks, aggregates and budgets passed. Explicitly documented float32 rounding in the water-only integral; no executed code, trajectory or score changed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-filtering.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-filtering.json)
