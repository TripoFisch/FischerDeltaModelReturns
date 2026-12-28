# Separating station sampling from salinity initialization

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-operator.html) · Delta salinity · 2026-12-04 · completed

Once-at-origin initialization improves five of six aggregate daily errors and 37 of 48 station-event errors, but worsens the storm and several western stations. Sampling changes explain part of tidal appearance, not most aggregate mean error. Shorter localization is not a general improvement.

## Question

How much of station error is output sampling, and how do endpoint-aware innovations and fixed shorter localization change once-at-origin initialization?

## Method

Preserve existing station defaults and add explicit channel-cell and junction sampling semantics.

Freeze six 14-day windows before scores; retain all eight targets and exact water/source controls.

Compare free state and four once-initialized states: legacy versus endpoint-cell innovations, each with existing 10 km and fixed 5 km localization. Evaluate each physical trajectory through both output operators.

## Measured

Exact baseline parity, source/state hashes and analysis EC-volume increments.

Shared-support daily, quarter-hour, regional, lead-time and tidal errors, with all gains and harms.

## Results

Daily MAE in µS/cm, free → once at existing 10 km: Sep 03 628.283→468.735; Sep 18 819.750→577.084; Oct 03 827.922→626.952; Oct 18 591.128→581.549; Nov 02 610.151→514.468; storm 523.133→538.757.

Thirty-seven station-event MAEs improve and eleven worsen. Port Chicago worsens in five cases by approximately 102–354 µS/cm; October 18 Collinsville worsens by 415.5. Storm harms include Port Chicago, Collinsville, Antioch and Jersey Point. Every local change is retained.

Days 8–14 MAE free → once:663.251→529.966,917.089→734.499,805.385→639.231,517.532→494.368,677.376→614.278,453.270→488.643 µS/cm. The last value is the storm regression.

Output-only endpoint sampling changes free aggregate MAE by roughly 0.17–4.47 µS/cm. Endpoint-cell innovations at fixed 10 km change aggregate MAE by less than 0.5 µS/cm. Fixed 5 km localization improves two aggregate absolute scores and worsens four relative to 10 km.

Emmaton once-initialized M2 amplitude remains 2.05–6.24 times observed with legacy output; fitted peaks are 0.93–2.33 hours early. Cell sampling reduces amplitude but does not eliminate the error or identify its physical cause.

All three simple pre-origin controls beat once initialization in the first four cases on their separate common mask; once beats all three in November 2 and the storm.

The independent NumPy audit passes 118,090 checks,1,104 station-branch-panel rows and 15,410 accepted daily branch rows. Frozen histories reproduce prior controls exactly. The later hardening patch passes 134 actual-native focused tests.

## Physics

The explicit API separates a finite-volume channel-cell mean from a mixed junction while preserving existing default interpolation. Source, water and baseline-state parity pass. Maximum normalized inventory residual is 1.6434e-9; analysis increments are explicitly accounted as EC-volume proxies, not kg salt. These tests do not prove either operator matches the field instrument.

## Prediction

Conditional initialization gains persist through week two in five cases, but the storm worsens. Strong pre-origin station baselines outperform the initialized model in the first four cases. These reused histories with known future forcing are not as-issued or probabilistic 14-day validation.

## Decision

Retain the explicit API and isolated-pool/configuration correctness fixes, preserve defaults, and do not promote 5 km localization or endpoint-cell innovations. Prioritize western-station and storm errors and physically justified observation/state representation; require strong baselines in subsequent tests.

## Limitations

Six fixed-calendar nonoverlapping 14-day windows; reused or previously exposed historical conditional comparisons, not independent untouched validation or as-issued forecast skill.

Only existing exact endpoint stations switch to the adjacent channel cell; interior points keep original interpolation. This is an explicitly different output operator, not proof a moving QUAL parcel or physical instrument measures the cell mean. Junction and channel-cell semantics are separate. No station moved.

No direct basin update; basin concentrations change through physical exchange. Preserve and report this limitation.

The first native preflight failed before events because an isolated pool without channel openings exposed an existing integer-accumulation bug; this was subsequently fixed and tested separately. The scored f 2/f 3 histories were not edited.

Broad Python test collection lacked optional pyproj for an unrelated runoff test; only the 134-test focused native suite is claimed.

Tidal-fit arithmetic was reviewed but not independently reimplemented in the NumPy audit.

## Reproduction

Baseline 36d350b359a3c3c549ec613bd45c665537447564 plus immutable f2 source archive 61845909584ce2e2a5d85ccae627edf0835bfebcb648116fbc7dc818aeb15457; declaration 06997ead4938240741f891eb89b2ee497a1758f86db0c8c7a60191daf3d38ae6.

Six bounded 1 CPU/1.5 GiB jobs, zero swap, shared research slice;944.594 event CPU seconds, maximum reported peak 1.1 GiB. Root owns worker restoration and GEFS remains unchanged.

Run run.py with the frozen region/run/gauges and consistent controls, one named event per process; score.py follows all six completions; audit.py independently recomputes from saved NPZ. Commands and source bytes are in the linked evidence.

## Record history

- 2026-12-04 · Opened and fixed plan before new model scores during the authorized one-hour autonomous research tranche.
- 2026-12-04 · Completed six frozen cases and independent audit; retained all western and storm harms and the separate causal-baseline mask.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-operator.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-operator.json)
