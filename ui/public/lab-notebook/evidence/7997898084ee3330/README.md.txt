# Separate internal particle steps from model exchange

The original24-case60/30/15-second comparison changed both internal integration
and `Region::step_to` exchange cadence. This four-case follow-up holds exchange
at300 seconds while changing the shared internal `MAX_DT` only in isolated
research source copies. It preserves exact control specifications and fields.
Production remains at its existing setting.

The frozen [plan](plan.json) predates these four outcomes. [RESULTS.md](RESULTS.md)
records every direction of change, all failed screens and the decision. Zero
spatial diffusivity is not deterministic: network routing, pool exits and enabled
mesh storage can still draw random values. Same seeds do not couple those paths
across different step counts. This isolates internal-step dependence, not solely
ODE truncation error.

Run against the retained native-i6 source, full-control and coupled24 receipts:

```text
python -m tools.validation.particle_step_isolation.run RESEARCH_ROOT NEW_RUN_OUTPUT
python -m tools.validation.particle_step_isolation.score RESEARCH_ROOT NEW_RUN_OUTPUT NEW_SCORE_OUTPUT
python -m pytest tools/validation/particle_step_isolation/test_score.py -q
```

The source copier changes exactly one constant in each new tree, builds
sequentially against the existing Cargo cache, preserves immutable binaries,
and executes exactly four cases with at most two processes. The main code and
native-i6 source are never edited. Reused control specifications must match after
removing only the prior caller timestep override; binary and output hashes and
all336 hourly ledgers are verified before scoring.

For archived inspection, extract both [core](evidence/replay-core.tar.gz) and
[prior coupled24](evidence/replay-coupled24.tar.gz) archives into one directory.
The shared [manifest](evidence/manifest.json) covers81 files, including raw logs,
specifications, source manifests, bounded commands and build/execution receipts.
[archive-verification.json](evidence/archive-verification.json) verifies every
combined byte. The run and score sources are also retained inside those archives.
The original failed local test import and launcher acknowledgement timeout are
documented in [execution.json](evidence/execution.json); neither changed a model
or scoring result.
