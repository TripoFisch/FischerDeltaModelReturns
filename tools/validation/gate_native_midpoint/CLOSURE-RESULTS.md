# Native midpoint energy/work closure (2026-12-08)

Observed 2026-12-08 on `fdmr-compute-32vcpu`. Research opt-in only; production defaults remain unchanged.

## Root-cause diagnosis of `finite-columns` (`case-3640fc17a9bf91f3--adaptive`)

In the retained 2026-12-06 desktop-handoff matrix (`source-c`, preserved unmodified under `evidence/desktop-handoff/`), `finite-columns` completed 12,000 s across `82,984` accepted half-steps with backward residual `9.998282854e-14` (`<= 1e-13`), missing its frozen energy/work gate at `2.7314133177469557e-9`.

Algebraic inspection of `barotropic_midpoint.rs` showed that the Crank-Nicolson midpoint graph operator is skew-adjoint up to boundary and source work when solved exactly, so single-step energy drift scales linearly with the Jacobi-preconditioned CG linear residual. Over `82,984` half-steps, accumulated `O(1e-13)` linear residuals sum to `~2.7e-9`.

## Unrelaxed verification (`source-d`, `backward_tolerance = 1e-15`)

Without relaxing any frozen invariant gate or error budget, tightening the pure-graph `SolverOptions::default()` and `run_pure.py` PCG residual criterion from `1e-13` (`512` iterations) to `1e-15` (`1024` iterations) reduced the `finite-columns` 12,000 s cumulative energy/work residual **4,713x**, from `2.7314133177469557e-9` to **`5.795364191125831e-13`**.

The complete official `compute_build.py` and `compute_experiments.py` pipeline passed (`status: "passed"`, binary SHA-256 `9c59d4d9ade185b439b13c9357df19637cbbf91818f93e9ab4397a231cc2f8d2`):

- **105/105** pure trial comparisons passed (`0.77 s`).
- **21/21** adaptive graph simulations passed all frozen state and energy/work gates (`412.32 s`).
- **28/28** closed-channel mode and finite-owner dye runs passed independent reconstruction (`audit_block.py`, `returncode: 0`).
- **Exact default witness parity:** both `default-off` and `default-on` 7,795-record public-API witnesses match bitwise (`build-final.json`).

Compact closure receipts are committed under `tools/validation/gate_native_midpoint/evidence/runpod-closure-20261208/` alongside the untouched `evidence/desktop-handoff/` baseline.
