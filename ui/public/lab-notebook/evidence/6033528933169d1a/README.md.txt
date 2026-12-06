# Routed tributaries below the last gauge

The live publisher omitted a tributary's discharge when it joined below the
receiving river's last gauge. It already used that tributary for heat mixing.
The Bear enters the Feather at 75.2945 km, below FSB at 61.0086 km; no receiving
gauge below that join supplied the missing flow.

`fdmr_runner.river_handoffs` now supplies the full routed mouth discharge once.
Upstream/coincident tributaries are already counted by the downstream gauge;
split shares and network-node interfaces are excluded. What-if changes enter
once through the already changed mouth series. Missing or invalid required
mouth flow fails the receiving reach and enters the existing cycle failure
ledger. A confluence beyond the last element midpoint is rejected explicitly:
the existing discretization has no downstream sample there. Extending that grid
is a separate change, not silently losing the inflow.

This repairs an interface, not the unresolved observed Sacramento water budget.
That diagnostic already includes Bear. Unobserved losses and storage between
the Bear gauge and its mouth and along the lower Feather remain unresolved.

A read-only audit of every configured river handoff also identifies
**Putah→Yolo** below the Woodland gauge. The same generic repair carries its
existing modelled mouth flow into the Yolo field. Cache enters at the Woodland
boundary and is already included in that gauge. Putah's seasonal impoundments
and intervening losses remain unresolved; no observed-mouth skill is claimed
for this interface. The Delta solver uses its separately configured boundaries:
this change does not replace them with the river publisher's mouth series.

## Controlled replay

The [frozen plan](plan.json) precedes numerical outcomes. Both April and November
use the immutable prior native observations, strict interpolation across only
allowed finite gaps, all contiguous supported blocks of at least 72 hours and
a fixed 48-hour spinup. Twenty-two grid samples are unsupported and remain
excluded. All four eligible blocks are reported; none is chosen for gain.

The replay isolates the 34.220 km Feather tail and the 19.181 km Bear reach.
It uses the existing routing engine but the explicitly historical research
area fits: Gridley 1987–1998 geometry transferred downstream, and the pre-event
Bear station relation transferred to its mouth. These are not contemporary
local channel surveys or the production hinged fit. Width is unused in this
Q/area/velocity comparison. The existing wave speed is unchanged by adding the
tributary. No independent mouth-flow, spill-travel or forecast score is claimed.

| Supported block | Feather mean before → after (m³/s) | Added mean (m³/s) | Added volume (million m³) | Mean velocity before → after (m/s) |
| --- | ---: | ---: | ---: | ---: |
| April 0 | 204.636 → 226.674 | 22.038 | 36.808 | 0.5384 → 0.5778 |
| April 1 | 228.318 → 249.527 | 21.209 | 2.691 | 0.5968 → 0.6366 |
| November 0 | 62.382 → 69.455 | 7.073 | 5.545 | 0.2319 → 0.2503 |
| November 1 | 48.982 → 49.649 | 0.667 | 0.166 | 0.1947 → 0.1966 |

These are amounts restored to the model, not errors against observed mouth
flow. Upstream field differences are exactly zero. Maximum Q−A×U discrepancy
is 5.69×10⁻¹⁴ m³/s. The original and final-guard runs have byte-identical four
field witnesses. Absolute UTC intervals, coverage, shapes and resource receipts
are in [the results](verification-final/results/results.json).

## Verification and reproduction

All **24** final regressions pass on compute, including actual native field-file
publication for ordinary and what-if runs and the configured Putah/Yolo/Cache
topology. An independent reviewer reconstructed
every saved cell and summary without importing production code: **673,544 scalar
checks**, maximum difference 7.45×10⁻⁹ m³ in integrated volume. The first attempt's
two test-fixture failures (missing required certainty configuration) are retained;
they occurred before replay. The reviewer also found the terminal-half-cell
omission and the final run verifies its explicit rejection.

From the repository root with numpy installed, the arithmetic audit is read-only:

```sh
python tools/validation/river_handoff_repair/audit.py .
```

With the project's Python/native dependencies installed on Linux, replay the
complete frozen source in a new temporary directory:

```sh
python tools/validation/river_handoff_repair/reproduce.py
python -m pytest python/tests/test_river_handoffs.py -q
```

The source archives retain inputs and exactly executed code. Original
results stay in `evidence/`; the 23-test guard run stays in `verification-final/`.
The 24-test topology extension is in `verification-topology/`, with the same
four field witnesses. Its first isolated archive omitted the existing Cache
geometry; the resulting fixture failure is retained before the corrected run.
Compute used 2 CPU equivalents, 7 GiB maximum and no swap inside the shared
8-CPU/22-GiB research slice; one numerical thread. The final numerical replay
used 0.548 CPU seconds and about 69 MiB process peak RSS. This inexpensive
accounting check did not need to saturate the machine.

Decision: retain the tested omission repair. Continue independently measured
Sacramento boundary/storage work and obtain contemporary lower-Feather geometry
and mouth-flow evidence before claiming improved prediction or travel times.
