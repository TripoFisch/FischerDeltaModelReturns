# Gate transport controls

This frozen experiment isolates the actual layered scalar update from momentum
and interface iteration. Its 24 cases preserve water and dye, but reveal strong
donor-cell numerical spreading. Read [the complete results](RESULTS.md) and
[the frozen plan](plan.json). It does not replace the live Gate carrier.

## Reproduce the retained evidence

From the repository root, with NumPy and pytest available:

```sh
python tools/validation/gate_transport_controls/reproduce.py
python tools/validation/gate_transport_controls/reproduce.py --hydraulics
python -m pytest --import-mode=importlib tools/validation/gate_transport_controls -q
```

The first command checks the package hashes, reconstructs the two compressed
fragments, verifies every returned file, independently rescores all 24 controls,
and checks three replay archives against their earlier published hashes. It
needs no network or native extension. The second additionally reconstructs 18
selected earlier hydraulic witnesses from the sibling Gate-prototype archive
and reproduces the post hoc oscillation diagnostics. It needs temporary disk
space for that earlier archive, but does not change it.

`evidence/archive.json` specifies how to reconstruct the ordinary `tar.gz`:
gzip-decompress each numbered fragment and concatenate the results in order.
The resulting archive contains `controls/` and `refactor-replay/`.
`returned-manifest.json` records every raw member's SHA-256.

For each control, `steps.csv` retains requested/accepted discharge, clocks and
native cap/uniformity diagnostics. `snapshots.csv` retains cell water, salt and
dye inventories at all nine common times for both profiles and layers.
`metadata.json` binds the case to the frozen plan. The independent scorer uses
analytic continuum cell averages and a Fourier recurrence for the exact
discrete donor-cell solution. Those are separate comparisons.

## Rerun the native controls

The exact executed source is `evidence/controls-source.tar.gz`; its file hashes
are in `source-stage.json`. After extraction, from its `source/` directory:

```sh
cargo test --release -p fdmr-math --features layered layered::
FDMR_TRANSPORT_CONTROLS_OUT=/new/output/directory cargo test --release \
  -p fdmr-math --features layered \
  layered::transport_controls::export_transport_controls \
  -- --ignored --exact --nocapture
```

The output directory must not already exist. The exporter calls the same private
transport kernel as the solver, with an explicitly prescribed carrier; it does
not substitute a second transport implementation. The public binding and
production numerical operations remain unchanged by the extraction. Final
source adds only a redundant test-only file guard and corrects one explanatory
comment after the recorded execution; CI checks the committed source.

The isolated compute run used two CPUs and at most 6 GiB within the existing
8-CPU/22-GiB research slice, without swap or installing a runtime. Exact launch,
build, test and completion output is retained. The three coupled regression
replays preserve 7,424,032 scientific array bytes, including moving/reversal
checkpoints. `execution.json` states which resource measurements come from the
completed service log.

To regenerate the figure after reconstructing the archive:

```sh
python tools/validation/gate_transport_controls/plot_results.py /path/to/controls
```

## Interpretation

No physical dispersion or vertical mixing is active in these controls. The
substantial spreading agrees with the current discrete method to roundoff.
Reducing the cell length improves all declared spatial comparisons; reducing
the transport timestep at fixed grid increases error in every declared pair.
This does not authorize increasing the full hydraulic timestep: its external
wave stability is a different constraint.

The earlier coupled 125 m/30 s anomaly has alternating spatial and temporal
errors in the retained endpoint snapshots. Native substep timings were not
recorded, so those diagnostics do not identify its cause. A future transport
candidate and a separate hydraulic stability experiment must retain this
baseline, all failures and all comparison groups. No real current, spill or
forecast accuracy gain is claimed here.
