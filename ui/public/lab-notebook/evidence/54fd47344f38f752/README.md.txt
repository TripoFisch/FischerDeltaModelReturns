# Gate hydraulic timing diagnosis

The retained 125 m / 30 s oscillation is traced to a repeating unequal native
step schedule in the pressure-kick/continuity-drift update. A pre-run linear
prediction identifies the observed growing spatial mode. Retiming removes the
large error in the original configuration, but a frozen changing-clock control
also reveals growth under equal partition. It remains a diagnostic, with
production defaults unchanged.

Read [RESULTS.md](RESULTS.md) for all controls and harms, and
[MECHANISM.md](MECHANISM.md) for the fixed linear assumptions. This is synthetic
numerical verification; no observed Gate, regional-current or forecast skill
was evaluated. Scalar reconstruction is a separate experiment.

## Offline reproduction

The package contains no uncompressed duplicate raw NPZ files. All 197 retained
raw files, source snapshots, inputs and failed launch/static-check receipts are
inside one lossless archive, split into 76 browser-downloadable gzip wrappers.
Each public file is below 8 MB. Download every `evidence/parts/*.gz` file plus
the small package files linked in the notebook. Preserve their relative paths.
`evidence/archive.json` records wrapper, raw-fragment, joined-archive and every
restored-member hash. `manifest.json` records every required public file.

From a checkout or a reconstructed download folder, with Python and NumPy:

```sh
python tools/validation/gate_hydraulic_diagnostic/reproduce.py
python -m unittest discover -s tools/validation/gate_hydraulic_diagnostic -p 'test*.py' -v
```

The default reproduction verifies all hashes, restores every raw file into a
new temporary directory, then reruns the frozen independent trace, modal,
standalone and coupled-budget scorers. It compares all resulting receipts to
the retained ones, including failures and all modes. It writes only into that
new directory and prints its location. Use `--output NEW_DIRECTORY` to retain
a named restoration, or `--quick` for full byte/hash verification without
numerical rescoring. Allow about 1.2 GB of free space. No native extension,
network access or new simulation is needed for this audit.

The archive preserves exact executed `source-b.tar.gz`, `source-e.tar.gz` and
the untouched baseline `48d8caff` source. Current documentation and packaging
helpers may be newer than those snapshots. The experimental Rust/Python
feature is `hydraulic-diagnostics`, off by default. Baseline and diagnostic
default binaries were compared bitwise before new cases; the scalar candidate
was never copied into this worktree.

Native rebuilding is optional and distinct from the offline evidence audit:

```sh
cargo test --release -p fdmr-math --features hydraulic-diagnostics
cargo clippy --release -p fdmr-math --features hydraulic-diagnostics --tests -- -D warnings
cargo clippy --release -p fdmr-py --features hydraulic-diagnostics -- -D warnings
```

Exact research export and Python replay commands are retained in the archived
`receipts/build-b.sh`, `run-c.sh`, and `run-e.sh`. They use new output paths,
one numerical thread, a 2 CPU / 6 GiB / zero-swap research slice, and a maximum
30-minute wall limit per batch. They do not install or deploy a model.

## Provenance and scope

`plan.json` was approved before the seven new replays. The independent initial
wave prediction was recorded before their outcomes. `plan-heldout.json` was
reviewed and corrected for periodic Fourier aliasing before the later controls;
its original draft is preserved in the archive. New predictions, including
the equal-schedule changing-clock instability, preceded those outcomes.

All earlier inputs are exposed retrospective evidence. The later synthetic
controls are new, but they are not independent field events. Prescribed basin
replays are one-way diagnostics; only the finite-column runs have responsive
basin inventory budgets. Homogeneous pressure and horizontal-water trace
identities apply to their declared no-wind/no-vertical-exchange cases, not to
arbitrary stratified, windy or mixed columns.

The tiny-volume concentration explanation and mode-15 amplitude follow-up are
explicitly post hoc analyses; the original untrimmed scores remain intact.
The independent root wave audit imports no producer scorer. A separate native
agent reviewed the trace insertion and identity signs without editing them.

## Suggested current-model note

The layered Gate prototype now has a reproducible numerical explanation for
the fine-grid hydraulic oscillation: repeating clipped native steps amplify a
short gravity-wave mode despite individual CFL compliance. Equal partition
reduces the original error, but changing exchange clocks still permit growth,
and substantial phase/amplitude error remains. Both schedules are retained as
research evidence; production defaults and regional carriers are unchanged.
