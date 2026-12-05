# Matched coastal currents: preserved controls and restored observations

`plan.json` freezes the comparison before new acquisitions or candidate outcomes.
The model fields and original observation scores have already been inspected in
earlier coastal experiments. Their reuse is retrospective development evidence.

This lane first reproduces the original raw-remapped WCOFS, existing carrier,
zero-current and exact observed 24-hour-repeat controls. A fresh provider-specific
NDBC cache supplies a **separate** matched observation cohort and coverage receipt.
It never silently replaces the old observations or borrows another provider's
history. Newly available radar after the frozen model window is coverage evidence
until an exact corresponding source/issue archive is available.

The primary operator is the model's surface 2 m view at the original physical
radar coordinates. Top-level and transported-depth panels remain separate. Radar
samples approximately the upper metre; agreement with a depth-mean or upper-100-m
carrier is a different physical question. WCOFS can assimilate related radar.

Candidate scoring requires its full physical-gate receipt and exact coefficient,
source, clock and geometry identities. No candidate may improve a score by dropping
observations. Candidate parameters must not be fitted to this radar cohort. Every
failed physical or observation gate stays visible, and no result here deploys code.

The later P3 candidate remains unadmitted because its interval construction did
not meet the declared optimizer-status rule. The conditional radar reader has
not run. Its coefficient inventory must match the independent physical audit
exactly, including relocated copies; substituted, extra or missing parts reject.
The compact physical-audit adapter and additive-budget reader support a separate
public postmortem of returned fields, without overriding failed statuses or
claiming better observations or dye transport.

The compute root is a fresh directory under
`/srv/fdmr-compute/research/coastal-current-contest-20261205n`. Jobs use at most
2 CPUs and 5 GiB, no swap, one numerical thread, beneath the shared
`fdmr-research-hour.slice` (8 CPUs / 22 GiB total). Public files must each remain
below 8,000,000 bytes. Existing experiment directories are read-only inputs.
