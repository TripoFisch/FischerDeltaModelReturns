# Restoring the Bear tributary flow missing from the lower Feather

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-handoff-repair-20261206.html) · River budgets and transport · 2026-12-06 · completed

A verified publication defect omitted a tributary below the last receiving gauge. The repair adds routed mouth flow once and passes native field-file and scenario checks. Four historical input-driven blocks quantify the restored water; they do not establish mouth-flow or travel-time skill.

## Question

Does each river-to-river handoff carry its discharge when no downstream gauge already includes it?

## Method

Trace ordinary and what-if publication independently of the observed Sacramento budget. Confirm Bear joins the Feather at 75.2945 km, below FSB at 61.0086 km; Yuba joins above that gauge.

Add full routed tributary mouth flow only below the receiving gauge. Preserve existing upstream gauge accounting and scenario changes exactly once; exclude split and network-node interfaces. Reject missing, invalid, duplicate and unsupported terminal-half-cell handoffs.

Freeze a replay plan before numerical outcomes. Use the old April and November native observations on all jointly supported blocks at least 72 h, a fixed 48 h spinup and the existing routing algorithm. Keep historical Gridley and Bear area relationships explicit.

## Measured

Twenty-four focused regressions run on compute, including ordinary and changed-release publication into native field files and the configured Putah/Yolo/Cache topology.

Four retrospective blocks retain FSB and Bear series, routed mouth flow and every before/after flow, area and velocity cell. Independent arithmetic reconstructs 673,544 scalar checks.

Strict interpolation retains 18 unsupported April and 4 unsupported November grid samples. Four contiguous blocks pass the predeclared coverage and routing-memory checks.

## Results

Mean added mouth flow is 22.038 and 21.209 m³/s in the two April blocks;7.073 and 0.667 m³/s in the two November blocks. Corresponding restored volumes are 36.808,2.691,5.545 and 0.166 millionm³.

The main April block changes Feather mean flow 204.636→226.674 m³/s and mean velocity 0.5384→0.5778 m/s. The main November block changes 62.382→69.455 m³/s and 0.2319→0.2503 m/s under the same old geometry.

Every upstream cell is unchanged. Q−A×U is at most 5.69×10⁻¹⁴m³/s. The independent reviewer reproduces all cell and summary arithmetic; final terminal-guard verification produces byte-identical four field witnesses.

Initial fixture failures lacked required certainty settings and preceded numerical replay. These and the reviewer-discovered terminal-half-cell omission remain recorded. The final topology extension first lacked Cache geometry in its isolated test archive; after including that existing file, all 24 regressions pass and the four numerical field witnesses remain byte-identical.

The same generic rule also selects Putah→Yolo below Woodland; Cache enters at Woodland and is already included. This topology check does not validate Putah mouth discharge. Seasonal impoundments, losses and the Delta solver’s separate boundary forcing remain unresolved.

## Physics

Restores an omitted routed discharge at a known interface while preventing double counting. It does not establish unsteady reach-wide continuity or contemporary local channel geometry.

## Prediction

No independent Feather-mouth observation was available for this comparison. The observed Sacramento budget already included Bear and remains unresolved. Restored flow and changed velocity are not predictive skill gains.

## Decision

Retain the tested handoff repair. Continue independent boundary, storage and travel-time validation; do not adjust observed Sacramento residuals or Gate velocities to fit this result.

## Limitations

Gridley 1987–1998 geometry is transferred downstream. The Bear gauge area relationship is transferred to its mouth; neither establishes current reach volume or backwater.

The research area fit is separate from production hinged shape selection; width is unused. Existing wave-speed timing remains unchanged after inflow addition.

Intervening withdrawals, drainage, storage and local solute travel remain unresolved. The current discretization rejects joins beyond its final flow midpoint instead of silently omitting them.

## Reproduction

Run python tools/validation/river_handoff_repair/audit.py . for the read-only independent reconstruction.

With native project dependencies, run python tools/validation/river_handoff_repair/reproduce.py; it expands the exact final source into a fresh temporary directory and compares every retained output array.

Compute used2CPU equivalents,7GiB maximum and no swap inside the8CPU/22GiB aggregate slice. The final numerical replay used0.548CPU seconds and about69MiB process peak RSS.

## Record history

- 2026-12-06 · Frozen at04:42:50UTC; run in isolated compute directories, independently reviewed, then repeated with the explicit terminal-confluence guard. Merge to main precedes deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-handoff-repair-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-handoff-repair-20261206.json)
