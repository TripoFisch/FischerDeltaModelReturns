# Native Gate pressure/continuity experiment

This ongoing experiment integrates the fixed-coefficient midpoint method into
the native Layered block behind the optional `hydraulic-midpoint` feature.
Production builds and regional settings do not select it.

[PLAN.md](PLAN.md) fixes the numerical/current/dye comparisons.
[AUDIT-BLOCK-PLAN.md](AUDIT-BLOCK-PLAN.md) fixes their independent audit.
The [laptop handoff](../../../docs/operations/HANDOFF-2026-12-06.md) records
the source branch, live baseline, compute paths and remaining release gates.

The new method admits one wet, homogeneous rectangular layer, prescribed-level
or closed ports, and zero friction/mixing/dispersion/wind closures. It evolves
fixed-reference pressure and continuity, without nonlinear momentum advection.
It uses shared signed water amounts for native volume, donor-cell scalars and
port ledgers. Explicit admission and transactional rollback prevent an
unsupported state from becoming an accepted update.

Build the Python extension with `--features hydraulic-midpoint`. The separate
methods are `configure_midpoint`, `advance_midpoint_transport`,
`midpoint_config`, and `midpoint_audit`; initialization helpers and the pure
`barotropic_midpoint_trial` expose manufactured controls. See
`python/tests/test_layered_midpoint.py` for executable examples.

Numerical verification runs on the compute server, not the publishing runner.
`compute_build.py` records its commands, source hashes, binding tests and
feature-on/off default witnesses. `compute_experiments.py` waits for a passing
build receipt and checks the binary hash before running the frozen comparisons.
Each subprocess has a bounded timeout; a bounded systemd service additionally
limits the entire queue. Completed failures remain in the receipt.

The producers are `run_pure.py` and `run_block.py`. The independent
`audit_block.py` reads the four block result directories and reconstructs
references, budgets and every declared pair. To test that checker:

```sh
python -m pytest --import-mode=importlib tools/validation/gate_native_midpoint/test_audit_block.py -q
```

The complete ADCP operator-ladder replay passed again in this session. It
reproduces the existing observed-current mismatch; the new single-layer
method cannot represent those vertical profiles. Numerical improvement and
observed Gate skill remain separate measurements.

The matrix finished before desktop shutdown. Read [HANDOFF-RESULTS.md](HANDOFF-RESULTS.md):
all 28 block audits pass, while one of 21 adaptive graph audits fails the
frozen energy/work gate. The research method remains unpromoted. Diagnose the
retained failure before changing the implementation; do not relax a threshold
after inspecting the outcome.
