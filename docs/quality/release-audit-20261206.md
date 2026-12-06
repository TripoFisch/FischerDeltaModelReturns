# Overnight integration audit — 6 December 2026

This addendum reviews the changes since the
[5 December software, display and documentation audit](release-audit-20261205.md).
The earlier measured display optimizations remain in place. This review does not
claim a new browser frame-rate measurement.

## Scope and module boundaries

The forecast-window calculation is a pure UTC record-axis module. The Delta
adapter reads native dataset shapes/attributes and written field headers; it
does not load the large hydraulic arrays, fill inputs or fetch observations.
The adapter is explicitly allowed at the existing model-driver seam. Optional
missing EC remains missing, and channel fields do not imply pool/node coverage.

The hydraulic trace and equal-step diagnostic are behind the
`hydraulic-diagnostics` feature. The energy-preserving midpoint experiment is
a separate Python research package on fixed positive geometry. Neither selects
a new operational hydraulic method. Frozen sources, clocks, failed launches and
scorer corrections remain part of the evidence rather than runtime dependencies.

Scalar reconstruction is isolated in `layered/scalar_transport.rs`. It uses the
already accepted water amounts, independently limits salt and dye, and falls
back for an entire donor when the stencil or partition is unsupported. It
does not clip inventories to conceal a deficit. The default remains donor cell;
test-only face-booking observers are absent from production builds. Python's
existing return tuple shapes remain intact, and in-memory clone/save/restore
retain the selector and last-successful-advance audit. A failed native advance
is not newly advertised as transactional.

Each public experiment has a bounded reconstruction path and independently
checked hashes. The midpoint package was reconstructed from all 92 raw files,
with its independent audit and pre-outcome closed-form oracle reproduced. The
hydraulic diagnosis similarly retained all 197 raw files and six audits.
Download-only checks use the actual notebook generator's outputs, without a
private checkout or server path.

The separate [midpoint time-accuracy package](../../tools/validation/gate_midpoint_accuracy/README.md)
restores 303 raw/scored/compact-prior
files from 132 public downloads. All 67 records pass the frozen audit, including
the intentional zero-commit refusal; 13,568,282 signed-error scalar comparisons
reproduce with a maximum cross-platform difference of 5.68e-14. The first
Windows reproduction and its failed comparison helper remain retained: ratios
of null-mode errors below the frozen numerical floor vary across platforms.
The packaging comparator records those ratios separately while still checking
underlying errors, floor membership and every decision. Scientific sources and
thresholds are unchanged. CI now runs its 11 analytic/refusal/integrity tests
and the portable full reconstruction. Tamper tests reject nonfinite values,
changed decisions, ordinary error changes and ratio changes above the floor.

The generator now serves retained logs, checksum files and the exact
`SHA256SUMS` basename as plain-text downloads, preserving their original bytes.
The 8 MB evidence cap and repository-path checks remain unchanged. Regression
fixtures check byte/hash identity and ensure raw content is not embedded as
HTML. The actual generated runtime downloads reproduce the 54-sample audit;
the scientific transport downloads reproduce both full experiment reports.

The transport package retains all 94 coupled runs, all 78 numerical sensitivity
comparisons and the exact baseline array comparisons. A frozen aggregate port
diagnostic mixed units and is not treated as a physical error norm; a separate
post-outcome decomposition reports every owner, port, quantity and direction
with its proper units. No acceptance rule or cohort was changed by that review.

## Correctness and compatibility

The forecast record checker distinguishes the requested targets, inclusive native
record axes and actual right-open published samples. It reports missing tails,
interior holes and duplicate samples separately for required channel flow and EC.
The published EC axis cannot hide a shorter native EC record. Header coverage
does not assert finite values, provider support or pre-origin availability.

The ordinary Delta cycle retains its numerical window and reports partial
coverage through additive metadata and a compact problem. Only a caller explicitly
requesting strict record coverage receives a refusal. The integration regression
compares native input hashes, geometry and FDF bytes with and without the metadata
path, including absent EC. Local pure/header checks pass; the native publication
test is exercised by the existing CI environment, which installs `fdmr_py`.
That native publication test passed in CI. The combined Rust source also
reproduces the unchanged default witness with and without the hydraulic
diagnostic feature, including both exact file comparisons.

Historical salinity forecasts and baselines remain frozen. Each observation
arrival is scored on its own actual received vintage. Expanded support, changed
values and missing targets are separate results; a changing aggregate is not
attributed to a changed model. The capture timer runs on compute independently
of this laptop and has an explicit end date.

## Scientific limits that affect release decisions

The changing-step hydraulic instability is independently reproduced. Equal
partition improves the exposed case but fails a held-out changing-clock control.
The midpoint prototype preserves its common energy and explicit boundary work,
yet coarse clocks still produce large state/phase errors. Both outcomes remain
visible; neither is a validated nonlinear layered Gate replacement.

The follow-up time controller meets the frozen 2.5% maximum weighted state-error
target in all 22 manufactured adaptive controls, with a worst error of 1.60466%.
Its integration CPU cost is 3.22 times the finer fixed control's cost across the
same cohort. The comparison uses the exact solution of the same spatial
discretization and every original output timestamp. It supplies neither a
pointwise velocity/level bound nor observed Gate skill; spatial dispersion,
nonlinear geometry, stratification, wet/dry behavior and real coupling remain
outside this result. Production solver defaults are unchanged.

The 19-hour carrier shortfall is a run-clock mismatch. It does not establish an
agency forecast horizon. Source masks and provider issue/availability provenance
must be captured before hold, repeat and fill operations erase their distinctions.
[Issue 267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267)
remains open for that work and a genuinely new longer issuance.

## Deployment and documentation

Complete changes must pass CI, merge to `main`, then use the existing official
runner and notebook deployment scripts. The release wrapper verifies exact
tracked source bytes, retains installed native/Python rollback packages and the
prior viewer, and holds the cycle lock through the update. Existing map assets
are rechecked by the official asset helper; an unchanged archive is not described
as a new map deployment.

The current-model description, format contract, Gate design, generated reference
and parameter links, and public notebook are updated with these changes. The
separate website's committed production mathematics remains applicable because
the research candidates do not change its advertised operational solver. Unrelated
website working changes are left to their owner.

Final source/deployment commits and CI/public verification receipts are retained
with the release handoff. An integrated source receipt does not replace the
individual experiments' exact source and binary hashes.

The T11 salinity round exposed strict-positive harm membership at floating-point
ties in both independent auditors. Their failed executions and exact sources
remain retained. Separate final auditors leave the old replay path intact,
independently check the same scores, and verify exact published harm membership,
order and values. Sign disagreements have an explicit numerical bound and remain
in the reports. Six adversarial tests cover missing/invented harms, incorrect
identities and magnitudes, nonfinite values and material disagreements; independent
review also checks duplicate rows. Final offline reconstruction covers all six
scheduled arrivals and 245,831 scalar checks. Forecasts and observations are
unchanged.

The warmed runtime audit measures roughly 1–2% default overhead and 39–44%
opt-in overhead in its two channel fixtures. Six balanced variant orderings
retain every timing, warmup rule, binary hash and identical default state.
The junction timings are too variable for a speed conclusion. No algorithmic
speedup or browser performance gain is claimed from this overnight change.
