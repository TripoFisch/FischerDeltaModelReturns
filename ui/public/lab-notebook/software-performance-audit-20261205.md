# Release audit: faster research, reliable inputs and honest documentation

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/software-performance-audit-20261205.html) · Coupling and restart · 2026-12-05 · completed

Adaptive replay CPU cost falls about threefold with identical raw outputs; a selected-column field reader uses 69.8% less peak memory. Drawing-data preparation is faster for salinity. Input recovery, missing-value publication and notebook races are repaired. These are software improvements, not new observed forecast skill.

## Question

Can we simplify module boundaries, remove misleading or unused code, and reduce measured costs without changing the frozen physical experiment outcomes?

## Method

Conduct parallel native/bindings, Python/runner and UI reviews after the frozen science studies. Retain their original plans, sources and failed results. This page is a retrospective consolidation of the separately recorded audit plans and benchmark receipts, not a new pre-registered forecast experiment.

Build fresh frozen and optimized native libraries. Run paired sparse restarts and 336-hour, 4096-parcel Richmond and Chipps clouds under identical inputs and declared resource limits. Compare whole raw output bytes, excluding no scientific fields; separately repeat sparse and dense checks after the final input-contract repairs.

Measure field assembly in fresh single-thread Linux processes using 12 days, 144 times per day, 16000 columns and two fields while selecting three stations. Check hashes and an independent analytic array. Compare finite ROMS output across 32 manufactured configurations and test missing-value behavior separately.

Compare identical deterministic drawing fixtures with exact output checks. Time color conversion, polyline lookup and full draw-data construction plus serialization. Preserve the rejected blanket binary-search attempt. These tests exclude actual map/GPU rendering, network traffic and solver work.

Review source and website equations together. Separate current defaults, selectable alternatives and research. Replace inferred notebook outcome badges with explicit reviewed metadata, preserving original measurements and failed outcomes. Test current-selection race handling and official main-only release guards.

## Measured

Native process CPU time and RSS, full raw JSONL equality, source/binary/forcing hashes and explicit failed-attempt receipts.

Field-reader peak RSS and exact numerical outputs; missing-data support, valid retry behavior and malformed topology rejection.

Drawing-data preparation duration and exact serialized payloads; paused redraw behavior; notebook response ordering and fallback; source/documentation consistency.

## Results

All twelve native benchmark executions retain byte-identical output. Richmond adaptive CPU time falls from 628.145325 to 204.463988 seconds (3.07 times faster); Chipps falls from 636.892691 to 209.680279 seconds (3.04 times faster). Final-source sparse and dense checks also match exactly. The optimized Richmond adaptive case still costs 7.09 times the default legacy case.

The field-reader benchmark falls from 824852 to 248792 KiB peak RSS, a 69.8% reduction (805.5 to 243.0 MiB). Both hashes and analytic values match exactly. Its single-run elapsed difference is not treated as an established runtime gain.

Thirty-two finite-input ROMS cases preserve exact results and masks. Missing wet velocity, wet level and EC now remain unknown instead of becoming zero or freshwater. Exact samples beside gaps stay usable; interpolation through gaps remains missing.

A malformed native field load no longer poisons a valid retry. WASM rejects incomplete triangle/edge/handoff arrays instead of truncating them. The final core gate passes 241 tests, strict Clippy and wasm32 compilation; actual Python and generated-WASM before/after examples are retained. The focused Python publication/runner suite passes 186 tests on compute.

Dense salinity draw-data preparation and serialization falls from 41.939 to 25.367 ms; sparse salinity from 9.031 to 5.813 ms. Dense plain rendering data is essentially unchanged (12.893 to 12.719 ms). Long-line lookup improves, while the actual 553-channel Delta fixture is essentially unchanged after rejecting a blanket binary search.

Paused maps can redraw retained data after zoom or geometry arrival without advancing physics. Notebook selection now resists late responses from previous experiments, with loading/error states and eight race/navigation tests. Physics/prediction/decision badges are explicit rather than inferred from words such as improvement.

The root reviewer independently reproduces the native audit: 458 retained raw files, twelve benchmark executions, two final-source cases and summary arithmetic all verify. The website guard also passes four real-Git tests, independently repeated; actual deployment remains conditional on reviewed main commits and integrated CI.

## Physics

Finite valid outputs are preserved in the controlled optimization comparisons, and missing support is more honestly represented. These repairs improve numerical contracts and transparency. They do not establish correct coastal circulation, a closed physical water budget or calibrated dispersion.

## Prediction

No new observational current, salinity, dye or forecast skill is demonstrated by this software audit. The earlier rejected coastal candidate, mixed adaptive accuracy comparisons and unresolved long-range forecast limitations remain unchanged.

## Decision

Retain the input, missing-data, module-boundary, display-preparation and documentation repairs after integrated checks. Keep the default legacy particle policy, default DSM2 and research switches unchanged. Merge reviewed code and generated documentation to main before official release.

## Limitations

The audit is broad but bounded; it is not a proof that every line or malformed geometry is safe. Dynamically registered plugins and frozen historical experiments were deliberately retained.

Native performance coverage uses two dense sites at one seed and sparse restarts, not a universal speed guarantee. Faster adaptive stepping is still much more expensive than the default and is not promoted.

Viewer numbers measure JavaScript preparation, not end-to-end FPS, worker latency or GPU rendering. A browser preview was unavailable in the coordinator environment; no observed visual-speed claim is made.

Partial ROMS columns still renormalize finite support, old transformed caches may have lost missing masks, and observation revisions are not all retained as-issued. The upstream coastal mismatch is not explained by these newly repaired missing-input cases.

Native raw replays are public, but full environmental forcing remains hash-bound on compute. Public reproduction verifies records and arithmetic; a new native physical replay needs those retained inputs.

Main ancestry and atomic activation do not guarantee full dependency-environment rollback or a cross-process lock inside the notebook edge helper. The official deployment sequence remains serialized. Measured performance and physical/predictive quality are separate claims.

## Reproduction

Read the three audit READMEs and their manifests below. For a standalone native audit reproduction, extract particle-audit-methods.tar.gz, then save the two linked compute-records archives into the extracted particle_adaptive_audit/evidence directory with their original names. This includes the WASM bytes needed by the hash checks. Run the extracted reproduce.py with a new output directory; it verifies records without executing those binaries. The Python audit bundle contains baseline source, raw receipts and scripts. Website-served .py.txt files should be saved with their .py name.

From the release checkout, run python tools/validation/particle_adaptive_audit/reproduce.py NEW_UNUSED_OUTPUT_DIRECTORY. It verifies exact source/archive identity, paired raw outputs, binding receipts and performance arithmetic without network or execution of archived binaries.

Run the Python benchmark in separate Linux processes as documented; its manuscript-like fixture is not a live-cycle timing. Run the viewer benchmark with the retained baseline and published geometry as documented in its README. Preserve failed/rejected attempts when comparing new optimizations.

## Record history

- 2026-12-05 · Retrospective audit consolidation after the frozen science studies. Separate source stages, failed attempts, exact-output checks and benchmark scope are retained. Documentation and explicit badge corrections do not rewrite prior scientific outcomes.
- 2026-12-06 · Preserved the previously published implementation description byte-for-byte before subsequent handoff changes; the experiment evidence no longer follows the evolving current-model document.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/software-performance-audit-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/software-performance-audit-20261205.json)
