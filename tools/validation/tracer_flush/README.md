# Live-field tracer flushing audit

This is a native replay of a frozen, coupled Delta/Bay/coast publication. It is
not an observed dye experiment or an archived as-issued forecast contest.
The browser notebook is generated from `docs/lab-notebook/entries/tracer-flush-20261204.json`.

Read [RESULTS.md](RESULTS.md) before using these results. Exact user click
coordinates and the browser WASM asset hash were unavailable. The initial
Richmond surrogate and the objectively selected deeper-water control are
declared sensitivity locations; neither is claimed to reproduce that click.

## Reproduction

1. Start from repository commit `36d350b359a3c3c549ec613bd45c665537447564`.
   The executed source archives preserve instrumentation, harness amendments,
   launch plans and the corrected routing source. Use the baseline or corrected
   routing version specified by each stage; do not apply the final correction
   retroactively to the baseline runs.
2. Recover the frozen field archive from the compute research store:
   `whole-system-hour-20261204f/bay/chipps-live-snapshot.tar.gz`, 315,844,065 bytes,
   SHA-256 `a3b79239e219141046db557659a4ecf4bef3910433f978741d071517ba7a4c1f`.
   This large input archive remains on the compute server. Public downloads
   contain declarations, geometry, source and outputs, not all underlying fields.
   Reproducing the integrations therefore still requires that input archive.
3. Extract the seven `results*.tar.gz` evidence archives into one scratch folder.
   They contain all saved results, executed specs and amendments, including the
   original intentionally stopped Delta pilot. Absolute input paths in specs
   must be remapped to the recovered field location without changing field bytes.
4. Build the standalone harness with
   `cargo build --release --manifest-path tools/validation/tracer_flush/Cargo.toml`.
   Run a spec with `tracer-flush-audit SPEC.json RESULT.jsonl`.
   Read the stage launch scripts for source/binary selection and instrumentation.
5. Analyze the extracted evidence with
   `python tools/validation/tracer_flush/analyze.py SCRATCH OUT`.
   This needs NumPy and Matplotlib. No model rerun is needed for the published
   figure and aggregate calculations.
6. `evidence/audit_completion.py` verifies final endpoints and the matched ownership fix.
   `../interface_budget/audit_tracer.py` independently verifies control parity,
   mass accounting and global Gate counters. Their receipts record input hashes.

All particles are conservative, each carrying one unit kg. Report percentages
are independent of this arbitrary release mass. The three random seeds measure
particle-sampling sensitivity, not weather/model/forecast uncertainty. Global
Golden Gate crossing counters sample every 300 seconds and can miss briefer
excursions. Hourly ledgers retain separate diversions, terminal exits and losses.

The raw-current counterfactual substitutes uncorrected remapped SFBOFS u/v while
holding published water levels, geometry and mixing fixed. It is an attribution
test, not a complete or mass-consistent source-model forecast. Its shorter
315–333-hour support is explicit; the main comparison uses the common first week.
