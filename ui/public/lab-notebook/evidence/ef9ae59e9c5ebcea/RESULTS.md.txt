# Fixed-carrier minmod candidate

The fixed opt-in candidate reduces scalar error in every prescribed comparison.
All 96 case/profile/layer groups improve in both common-time RMS relative L1
and concentration error. All 768 individual noninitial panels also improve in
L1, concentration RMS and maximum concentration error. These are synthetic
transport results with an imposed carrier, not measured Gate skill.

| Measure across all 96 groups | Smallest reduction | Median reduction | Largest reduction |
| --- | ---: | ---: | ---: |
| Common-time RMS relative L1 | 17.99% | 45.74% | 80.67% |
| Common-time RMS concentration error | 15.56% | 37.98% | 78.73% |

The candidate remains diffusive. After a complete reversing cycle at advective
Courant 0.002, the exact solution returns the original 1 km patch. The fraction
outside that original support is:

| Cell length | Donor cell | Limited linear |
| --- | ---: | ---: |
| 500 m | 69.19% | 59.49% |
| 250 m | 60.08% | 42.01% |
| 125 m | 48.31% | 25.84% |

At 125 m, the fraction beyond a further 250 m buffer falls from 29.26% to 8.36%.
For the corresponding smooth profile, common-time RMS relative L1 falls from
0.0860551 to 0.0166315; final relative L1 falls from 0.129871 to 0.0247827.
The opposing-layer cases retain the same individual inventories and are included
in every aggregate. The full report retains all 768 signed differences, including
any below the predeclared accounting envelope; none are harms in this matrix.

## Hard checks and support

All 48 cases pass 4,126,192 analytic/support/carrier checks and 8,895,488 actual
booking checks. Every donor-cell step and snapshot CSV is byte-identical to the
preceding published experiment. The donor-cell Fourier recurrence remains a
hard baseline check. The candidate's difference from that recurrence is labeled
as a different-method diagnostic, while both schemes use the same analytic
periodic cell-average truth, clocks, masks, positivity and bound checks.

Every actual step retains per-layer totals and reconstruction/fallback counts.
The first and last step in each T/8 interval additionally retains the whole grid's
requested/accepted water and actual scalar face, retained and incoming amounts.
An independent trapezoidal integral reconstructs these donor partitions. This
is not a claim that every intermediate full field was independently retained.
Trace-on/off parity is checked at every witness step, before examining outcomes.

Maximum per-layer dye drift is 2.00e-12 kg; water drift is zero. Maximum salt
drift is 1.55e-5 psu mÃ‚³. Maximum independently reconstructed partition residual
is 2.98e-8 in the mixed salt/dye inventory checks, and the actual owner-accounting
residual is 5.96e-8; salt inventories reach 1.2e9 psu mÃ‚³ per layer. Tiny-mass
partition acceptance uses an absolute roundoff scale, not a relative guarantee.

The candidate records 13,350,556 nonzero dye reconstructions and 1,220,964
zero-slope dye decisions. All 14,571,520 salt decisions are zero slope. There are
no dry, topology, port, dispersion, budget or invalid-partition fallbacks in
these fully wet periodic controls. Those unsupported paths are exercised by the
separate native invariants; this periodic matrix cannot establish their accuracy.

## Reproduction, failures and cost

Local read-only reproduction verified all 288 raw files, reran all checks and
compared 113,849 report values. The largest floating difference from Linux was
4.66e-10, within the declared reproduction tolerance; decisions and counts agree.
Raw evidence is split into five files below 5.5 MB each. The report is 5.22 MB.

The full layered suite passed 26 tests. Final source also passed nine focused
candidate/observer tests, strict Clippy, formatting and the untouched-baseline
public-API witness: 7,795 float records over 85 dynamic steps agree bitwise.
Twenty-four independent Python scorer/audit tests passed. The candidate is part
of cloned native state; no disk restart capability is claimed.

All failed preparations remain visible: native-a had an incorrect expected
counter split (six zero-slope and four no-outflow donors, not ten zero-slope);
native-b and native-d stopped on style-only Clippy checks; native-c passed all
tests and then encountered a missing timing executable. No numerical limiter
was changed in response to accuracy outcomes. Later binding preparation is
separately archived and did not produce this matrix.

The capped matrix consumed 89.34 CPU seconds and peaked at 512 MB. Exporting
all donor controls took 6.20 s and candidate controls 13.86 s, including audit CSV
I/O. Three warm short public-API runs took roughly 0.020 s on the untouched
baseline and 0.029 s on candidate-default. These include Cargo startup and I/O,
are too short/noisy to establish kernel overhead, and do not claim equal cost.

## Decision and remaining gates

Keep donor cell as the production default. The prescribed-carrier accuracy gate
passes. The separately frozen Python-coupled phase below is also complete. No hydraulic scheduler change is mixed into these results.

The candidate has not established temporal order with changing layer geometry,
accuracy at junctions/ports, active horizontal dispersion, real mixing,
north-south Gate structure or observed spill/current skill. Altered salt can
change subsequent density forcing even though momentum and water equations are
unchanged. Passive dye itself must remain hydraulically inactive.


## Frozen coupled phase

The unchanged 31 primary, six refinement and five fine-control declarations ran
with both the untouched donor-cell binary and the candidate. Five zero-dye
stratified copies per scheme bring the total to 94. All 94 completed and passed
7,703,520 independent water/salt/dye budget checks. All 707 scientific arrays
from the 42 original baseline cases match bitwise. The original hydraulic
scheduler was retained, including its previously identified sensitivity.

Coupled retention is numerical behavior, not an accuracy measurement. At
125 m and a 7.5 s exchange step, final Bay/channel/coast dye changes from
0.931/97.140/1.879 kg to 0.016/99.935/0.048 kg. The anomalous 30 s exchange
case changes from 4.407/88.149/7.191 kg to 0.164/99.409/0.420 kg. More dye
remaining in the channel does not establish the true coupled answer or repair
the carrier anomaly. Non-density velocity histories differ by at most
3.84e-11 m/s. In stratified density exchange, changing salt reconstruction
changes subsequent density forcing: maximum velocity differences reach
0.370 m/s. This is retained as a material behavior change, not a skill gain.

All 10 zero-dye pairs have exactly zero observed velocity and basin
level/interface/salinity differences. The two-layer 60 s pairs change Picard
iteration counts by at most one; other zero-dye pairs have no iteration change.
Actual accepted boundary residuals and original tolerance units are retained.
This finite cohort does not imply general bitwise passive-dye independence of a
coupler whose stopping condition includes dye. Separate native API tests enforce
dye-independent hydraulics with identical accepted boundary inputs.

Accepted candidate advances record 22,995,083 nonzero salt reconstructions,
26,297,356 zero-slope salt decisions, 12,083,918 nonzero dye reconstructions,
37,208,521 zero-slope dye decisions, and 1,708,447 no-outflow decisions per scalar.
Each scalar also records 5,433,172 port fallbacks, 18,462 dry-stencil fallbacks
and 648 whole-donor floating-budget fallbacks. Dry/budget fallbacks occur in the
four- and eight-layer density cases and their zero-dye copies. Every case's
counts and fractions remain public. Counts exclude rejected Picard trials.
The untouched baseline has explicitly unavailable reconstruction counters.

A post-run descriptive audit retains all 39 declared refinement comparisons
per scheme (78 total), including signed common-time changes. Identical layouts
compare raw fields; different grids/layer counts compare complete owner
inventories and cumulative gross port transfers. No physical-depth mapping is
invented, and layer-count changes also alter the top-10 m release projection.
These are numerical sensitivities, not errors against observations.

The coupled matrix consumed 1,222.07 CPU seconds and peaked at 1.10 GB under
2 CPU, 6 GiB, zero-swap and 1,800 s limits. Both binaries, source archives,
commands, failures, audit decisions and raw histories are retained. Thirty
binding/API/coupling tests and seven wrapper/scorer regressions passed before
execution. Binding-f failed a Clippy style check; binding-g built successfully
but its first test collection lacked staged legacy harness files. Both failures
are retained and the corrected staging passed all 30 tests without changing
numerical transport. The default and legacy tuple shapes remain unchanged.


Clean download-only coupled reproduction verified all 393 archive members and
44 original reference files. It reproduced 3,093,855 main report values and
2,193,857 sensitivity report values exactly, including all 7,703,520 budget
checks and 707 baseline array comparisons. Seven archive/refusal regressions
pass. An initial local test invocation could not access the default temporary
folder; an explicit writable temporary directory resolved that environment
failure without changing source.

At 125 m, the 60→30 s and 30→15 s comparisons retain maximum velocity changes
of about 0.277 and 0.275 m/s under both transport selectors. From 15→7.5 s,
channel dye changes by −0.0004166 kg with donor cell and −0.00000679 kg with
the candidate. These are descriptive sensitivity values, not an independent
accuracy reference. All 78 comparisons, signed owner changes and common-time
support remain in the full archived report and compact sensitivity summary.


The original frozen sensitivity report's cross-owner signed mean can cancel
redistribution, and its overall cumulative-port RMS combines incompatible
units. Neither is interpreted as a physical error norm. A separately labeled
post-outcome decomposition reports every Bay/coast/channel inventory and every
port's water/salt/dye inflow/outflow independently, with units, signed final and
mean changes, RMS and maximum change. It includes all 78 pairs and introduces
no new acceptance rule. The original reports and raw witnesses are unchanged.


## Warmed runtime audit

A separate frozen efficiency check compares the already built untouched binary,
candidate default and opt-in candidate on a homogeneous channel, stratified
channel and stratified four-arm junction. Every variant runs the same warmed
100-advance trajectory batches, with initialization/reset/state access and I/O
outside timing. Six balanced order permutations give 54 samples; every timed
wall and process-CPU interval exceeds 1.07 s. Default final-state and last-port
report hashes agree exactly, as do native substep counts in all three variants.

| Fixture | Default / untouched median wall | Opt-in / untouched median wall |
| --- | ---: | ---: |
| Homogeneous channel | 1.0188 | 1.4425 |
| Stratified channel | 1.0112 | 1.3923 |
| Stratified junction | 0.9876 | 1.8158 |

The channel fixtures show about 1–2% default overhead and 39–44% opt-in cost
in this public API workload. Junction timings vary strongly: untouched samples
span 1.08–1.96 s and opt-in samples 1.43–2.61 s. No junction speed claim is
made from that noisy ratio. All CPU/wall samples and min/median/max values are
retained. These measurements include Python/native conversion and report
construction and are not Rust-kernel-only or production throughput estimates.

The homogeneous fixture reports shear-instability diagnostic counts because
its stratification threshold is zero; configured instability exchange is zero.
These are not refused steps or a numerical failure indicator. Stratified
fixtures report zero such counts. All default counts match the untouched
binary; opt-in counters and state remain separately retained.

The benchmark uses rustc 1.100.1 release builds on the recorded AMD Ryzen AI
MAX+ 395 machine, with source/compiler/binary/machine hashes. It consumed
122.73 CPU seconds and peaked at 70.1 MB under a 2 CPU, 6 GiB, zero-swap,
600 s cap. No optimization or numeric parameter changed after timing. These
measurements concern the isolated scalar-source binaries; any combined release
still requires its separate exact-default parity and build checks.


The earlier clean-folder checks assembled original package files directly;
they did not test the notebook generator. A later check used only the actual
generated notebook manifest and its evidence URLs (including text-renamed
Python, log and SHA receipts). It verified and restored 165 downloaded files
into a fresh directory, then passed the complete manufactured, coupled and
unit-separated sensitivity reproductions. The receipt records the exact
generated manifest and entry hashes; no source-checkout files supplied that
closure. Runtime additions are separate from this tested scientific closure.
