# Golden Gate flushing, return flow and a repaired tracer handoff

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tracer-flush-20261204.html) · Delta–Bay–coast tracer transport · 2026-12-04 · completed

Ninety-nine recorded trajectory runs separate Gate escape from return flow, reproduce Chipps retention, and eliminate a real ownership-cut parcel loss. They do not establish that the offshore currents or flushing times match reality.

## Question

Does the live dye retention arise from currents, tidal return flow, geometry, numerical handoffs or the interpretation of the displayed statistics?

## Method

Freeze publication regional20261205T0115Z and replay its default DSM2 Delta, corrected SFBOFS Bay and coastal fields through the native Region engine. The live publication content token is not a Git revision.

Declare approximate Chipps, Delta-side, Richmond and Gate controls. Select the deeper Richmond triangle from bathymetry before examining its outcomes. Exact browser click and loaded WASM hash are unavailable; the earlier user eddy release is excluded.

Compare four November 21 UTC release phases, published versus advection-only mixing, a raw-u/v attribution counterfactual, baseline versus repaired routing, and three random seeds per final Richmond case. Ninety-nine runs include reused controls and one deliberately stopped failed pilot, not 99 independent events.

Track unique parcel identities across networks and meshes; count physical Gate exits and returns every 300 seconds, independently of the farther-offshore Bay/coast join. Preserve diversions, losses and censored cases explicitly.

## Measured

32,718 hourly conservation ledgers, final support of each run, joined-domain parcel losses, unique Gate departures/returns, current outside mass and upstream regional entry.

Raw-current support is 315–333 hours by phase; published final cases run 336 hours. Common first-week comparisons avoid extrapolating raw fields.

User screenshots and typed flood/ebb readings are qualitative model-output reports, not observed environmental validation.

## Results

A diffusion reflection could overshoot an internal ownership cut without a handoff. Sixteen matched field cases lose 17 parcel units in total before the fix and zero after it; the largest old case loses 0.17%. All 87 Rust crate tests pass, and the new regression fails on old code.

All 32,718 saved hourly ledgers close exactly when explicit losses are included. Three tagged controls have exact trajectory parity; an independent review passes 176,361 checks. All 24 final runs reach their declared endpoints.

At seven days the deep-water Richmond control has 45.50/66.90/71.40/99.89% ever outside the Gate for 00/06/12/18 UTC releases, but only 5.62/44.82/12.69/42.09% outside at that instant (means of three seeds). Release-phase effects exceed random-seed variation.

Replacing corrected u/v with remapped raw u/v gives 4.05/30.16/8.18/99.45% ever outside and 0.33/18.44/0.79/25.90% outside now. This held-geometry/level counterfactual is not a complete source-model forecast; faster escape does not prove better prediction.

The initial Chipps control retains 3,584 parcels in Bay, 509 in Delta and 3 diverted after 14 days. Three are outside the physical Gate at the final hour; none enters the separate coastal mesh. Zero coastal entry and zero Gate escape are different claims.

The independent interface audit finds outward default net Delta-to-Bay water transport, +225.35 m³/s over 14 days. This rejects a wholesale reversed discharge explanation, but does not validate local plume transport.

Late offshore audit: three Bay handoff midpoints fall outside coastal geometry; native acceptance relocates them by 575–2,080 m. This known source-grid coastline mismatch is now quantified as a transport discontinuity. A nearby artificial model shore edge is a candidate explanation for the straight plume edge, not an exact screenshot match.

## Physics

The ownership repair demonstrably improves conservation under the existing routing rules. Neither the rule reflecting diffusion-only join crossings nor the dispersion coefficient has been physically validated by this test. Large retention and return flow remain unresolved against reality.

## Prediction

No observed dye benchmark or archived as-issued forecast is scored here. Three random seeds describe particle sampling only, not probabilistic forecast uncertainty. No 14-day predictive-skill claim follows.

## Decision

Keep the tested handoff repair and clearer metric wording. Do not tune seaward drift to force a visually pleasing flush. Prioritize the Bay/coast seam, observed nearshore vector and transport validation, and global cross-model visit accounting.

## Limitations

Exact browser click and WASM hash unavailable; declared location/phase sensitivities are not an exact reproduction.

The full 315.8 MB forcing archive is retained with its hash on compute, not included in the public downloads; a full integration rerun still requires it.

Existing viewer Gate visit statistics are Bay-mesh scoped and can close at a Delta transfer. The global classification here is diagnostic; wording improvements do not repair every production cross-domain metric.

Five-minute crossing sampling can miss brief excursions. Broad Suisun/Carquinez entry is not an exact Martinez station arrival.

Raw-u/v retains published levels, mixing and joins and may violate matched water transport. It is an attribution counterfactual.

A user-reported sharp offshore plume edge prompted a separate Bay/coast geometry and current-continuity audit; connectivity and total flux alone do not certify a seam.

## Reproduction

Follow the README, recover the hash-addressed frozen forcing archive, use the stage-specific source and specs, and run the native harness.

For result-only reproduction, unpack all results archives into one directory and run analyze.py; the figure uses Matplotlib. Independent audit scripts and receipts are linked.

## Record history

- 2026-12-04 · Opened after live dye-retention reports; retained the failed original pilot, froze explicit amendments and counterfactuals, and completed the independent conservation/endpoint audits. Source fixes are prepared for official workflow deployment; this record does not claim they are live.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tracer-flush-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tracer-flush-20261204.json)
