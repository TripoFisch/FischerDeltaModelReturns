# Gate transport candidate

The first fixed-carrier comparison is complete. All 96 grouped accuracy
comparisons and 768 individual-time panels improve; conservation, positivity,
support and independent transfer-accounting gates pass. See [RESULTS.md](RESULTS.md)
for effect sizes, residual spreading, costs and limits. Production stays on
donor cell. All 94 separately frozen coupled runs also complete with conservative budgets; coupled retention is behavior, not an accuracy measurement.

Run `python tools/validation/gate_transport_candidate/reproduce.py` to verify
all 288 raw files and reproduce the complete comparison offline. It reads the
package and extracts only into a temporary directory. About 400 MB free space
and NumPy are needed. `--temporary-parent PATH` selects that temporary location.
Run `python -m pytest --import-mode=importlib tools/validation/gate_transport_candidate`
for independent scorer tests; binding tests explicitly skip without the private
candidate extension.

This is an isolated, opt-in experiment based on main
`48d8caff4752a5bdccb03a6e1ed72ba873e3e92b`. The default donor-cell scheme stays
unchanged. No regional configuration or deployment selects the candidate. The separately tested Python selector is available explicitly for research.
The controlling design is the unchanged
[frozen candidate proposal](../gate_transport_controls/evidence/next-transport-candidate.md).

`Block::set_transport_scheme(LimitedLinearMinmod)` selects reconstruction in the
same accepted-water scalar kernel used by real advances and manufactured
carriers. Salt and dye use the same partition routine with independent slopes
and independent fallback decisions. The selector is part of the cloned native
state; no disk restart is claimed.

Each donor must have two distinct cell neighbors through its two actual incident
faces. Local face order defines the volume coordinate; exchanging the labels
negates the slope and exchanges the strips. Self-loops, duplicate/parallel
neighbors and ambiguous topology fall back. Port-adjacent donors fall back,
as do donors beside a neighbor without two valid path ends (the one-cell junction
buffer). Neighbors on a valid path may themselves adjoin a port. The stencil
never trusts `prev`/`next`. The current `H_MIN` wetness rule is used for all three
cells. A configured nonzero dispersion closure selects the complete original
horizontal update, even if the instantaneous flow is zero.

Partitions are computed for the whole donor before face accounting. Accepted
`q*h` supplies each outgoing strip. Retained, incoming and face amounts come from
that same partition. A nonfinite, unbounded or negative proposed partition is
refused before booking. Closure uses the existing `64*EPSILON*max(M,1)` roundoff
scale and never adjusts accepted mass. Even a roundoff-only excess of the sum
of actual outgoing strips over held water falls back as a whole donor, without
rescaling water. Zero slope and no outflow take the original arithmetic.

Report counters distinguish reconstructed nonzero slopes, zero slopes, no
outflow, and each fallback reason separately for salt and dye. The default
selector leaves these counters zero. Vertical processes continue after the
horizontal update and read the resulting inventories.

Pre-execution independent review supplied this rational oracle: volumes
`(2,10,18)`, concentrations `(0,2,5)`, slope `3/14`, outgoing strips `(3,6)`:
left `15/4`, right `102/7`, retained `47/28`, sum `20`. At full exhaustion
`(4,6)`, amounts are `38/7`, `102/7`, `0`. Tests use the actual production kernel
with reversed face representations and a water-limited oversized request.
The independent IEEE754 fixture `(0.1+0.7)*0.3 < 0.1*0.3+0.7*0.3` exercises
the whole-donor roundoff fallback. The reviewer recommended the junction buffer
and emphasized preserving both retained mass and the identical incoming face
amount, not applying per-face guards after accounting.

The bounded first phase ran existing layered tests and nine candidate
invariants: rational strips/exhaustion, nonuniform divergent and convergent
constant concentration, bitwise zero-slope/dispersion fallback, port drain/fan-out
and reversal, dry/duplicate/self-loop/junction fallbacks, passive-dye independence
with vertical exchange and cloned continuation, independent scalar rejection,
accepted-volume roundoff, and observer-on/off parity. `baseline_identity.rs` is compiled unchanged
against both the untouched baseline and candidate default; it exports every
public state and per-layer port-budget float as bits over 85 dynamic steps.
No invented fixed velocity is attributed to those dynamic advances.

Before execution, freeze source archives, this note, the selected commands and
test/witness source. Use an isolated compute directory and service in
`fdmr-research-hour.slice`, at most 2 CPU, 6 GiB memory, zero swap, two Cargo jobs
and one numerical thread, with a finite 900-second wall limit. Do not install
into any production Python environment. Preserve every failed attempt.

The comparison plan and exact source/scorer were frozen before all 48 exports.
`evidence/matrix-a/manifest.json` binds the native-e source archive, source files,
scorer, plan and prior baseline manifest. `comparison.json` retains every metric;
`archive.json` reconstructs the full raw files. Earlier failed source archives
and logs remain under their named attempts. This phase supports reduced scalar
error with prescribed carriers; it does not demonstrate physical mixing or real
Gate skill.

Suggested current-model paragraph: An opt-in limited-linear scalar candidate
reduces error in all 96 frozen manufactured groups while retaining exact default
donor-cell results and conservative accounting. The production transport default
is unchanged. All 94 synthetic coupled cases pass accounting gates, but altered salt-density feedback and hydraulic sensitivity prevent an observational or coupled accuracy claim.


Python research callers may use `set_transport_scheme("LimitedLinearMinmod")`;
`transport_scheme()` reports it and `transport_audit()` reports the last
successful advance's named salt/dye counters. Changing the selector does not
clear that prior audit. Save/restore/fork preserve selector and audit; fork has
no saved rollback slot. Invalid selector names are refused before mutation.
Existing advance tuple shapes and error semantics are unchanged; failed native
advances are not newly promised transactional rollback.

Run `python tools/validation/gate_transport_candidate/reproduce_coupled.py` to
verify and reproduce all 94 coupled audits, original-baseline identity and all
78 sensitivity reports from the downloadable package alone. It uses NumPy and
about 2 GB temporary storage. The complete compressed raw bundle is split into
files below 8 MB. `DOWNLOAD.md` gives the exact dependency closure.

After combining this source with any separately developed hydraulic changes,
repeat the default public-state bitwise witness, all native invariant tests,
feature-gated hydraulic tests and Python selector/legacy API tests. These frozen
receipts establish only the exact isolated source and binaries named in them.


`python tools/validation/gate_transport_candidate/audit_runtime.py
 tools/validation/gate_transport_candidate/evidence/runtime-a` independently
checks the 54 warmed timing samples, default identity, declared workload and
reported min/median/max ratios. See RESULTS.md for scope and noisy junction
ranges; this audit does not declare a performance threshold or production rate.
