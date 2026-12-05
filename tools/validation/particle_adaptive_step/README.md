# Adaptive particle advection: bounded numerical experiment

This experiment starts from repaired main revision `c5dd86a`. It asks whether
local refinement of deterministic motion can improve numerical trajectories
without changing the outer clocks for diffusion, storage, weathering or region
exchange. It does not change the production default, source currents, geometry
or physical coefficients. Neither numerical reference is an observation.

## Method and supported scope

The [first-stage declaration](plan.json) fixes two absolute local budgets:
1 cm and 1 mm per 60 seconds. A full midpoint step is compared with two half
steps; the endpoint difference divided by three estimates local error. Accepted
intervals use the two-half result. The budget scales with interval duration,
including after rejection, and intervals split at published time knots.
The compensated transport streamfunction's quadratic time bubble is preserved.

The opt-in path applies only to forward, nonfloating, mean-view dye. It samples
deterministic velocity at the actual stage times, including a release born
partway through the outer step. The original frozen outer-midpoint depth and
diffusivity still govern the one existing random increment. Adaptive trials
draw no random numbers. Storage, weathering and visits keep the outer clock;
the final existing walk combines the new deterministic displacement with the
original diffusion increment. Changed positions can change later stochastic
branches, so whole trajectories are not promised to remain coupled.

Every crossed triangle must have finite current/depth support and nodal depth
at least `MIN_DEPTH` at both ends of its time interval. These conservative
checks can reject a path through an otherwise wet portion of a partly dry cell.
Missing nodes, missing time intervals, physical shore/sea/handoff events, and
controller exhaustion explicitly fall back to the original outer step.
The final deterministic chord is checked too. Counters separate attempted and
completed outer steps from each fallback; trial-work counters include work
discarded when a later portion falls back. Floating substances, other views,
backtraces and display particles keep the original integration path.

The endpoint estimator is **not a bound on the entire trajectory error**.
Twelve refinement levels and 4,096 attempts bound work per outer step; hitting
either limit is an unresolved fallback, not numerical convergence.

## What the short restarts establish

Fifteen fresh six-hour runs restart the identical native coordinate bits at
48, 72 and 120 hours. Arms are legacy 60/15/3.75 seconds, and both adaptive
budgets with the outer step still 60 seconds. Exchange remains 300 seconds.
All 90 hourly mass ledgers close. All 36 fresh legacy60/15 coordinates reproduce
their original continuations exactly. All adaptive steps complete without
boundary, missing-data, dry-cell or exhaustion fallback in these three windows.

| Six-hour endpoint RMS across the three windows | Legacy 60 s | Legacy 15 s | Adaptive 1 cm | Adaptive 1 mm |
| --- | ---: | ---: | ---: | ---: |
| Relative to fresh 3.75 s reference | 1.902552 m | 0.322822 m | 0.290595 m | 0.120250 m |
| Relative to retained 7.5 s reference | 1.899519 m | 0.310051 m | 0.261814 m | 0.089718 m |

The tighter candidate passes the declared twofold pooled improvement and
no-window-more-than-25%-worse admission gate against both references. However,
**each candidate is worse than legacy60 at 4 of the 18 intermediate hourly
checkpoints against either reference**. Legacy15 also beats the tighter
candidate at the 48- and 72-hour windows. Endpoint gains are not uniform
pathwise improvement, and 1 mm is not truth or a 14-day accuracy guarantee.
As a post-outcome descriptive comparison, the archived fixed 7.5-second paths
have endpoint RMS **0.040133 m** against fresh 3.75 seconds: closer than the
adaptive 1-mm result. This stronger simple comparator remains explicit and
does not retrospectively change the declared admission test.
The [independent arithmetic audit](evidence/independent-restart-audit.json)
recomputes all 144 reported distances and both admission decisions directly
from the retained coordinates; its exact executed source is retained too.

Ten focused regressions cover exact constant flow, strain, rotation and large
coordinate translations, internal velocity-gradient changes, time knots,
quadratic transport, late births, conservative wet/finite support, boundary
fallback and exact-bit stochastic/storage parity. The accepted snapshot passes
all 109 compute tests and strict Clippy. Manufactured before/after errors remain
in the raw `MANUFACTURED` log records.

## Final dispersed-cloud stage

The [conditional declaration](cloud-plan.json) fixes 18 runs: the original
phase-zero Richmond and Chipps releases, three original seeds, 4,096 parcels,
the full 336-hour horizon, and legacy/1-cm/1-mm policies. All use the same
60-second outer clock, 300-second exchange, forcing, diffusivity and storage.
The six fresh legacy cases exactly matched all 2,016 original repaired
hourly rows before the twelve adaptive cases were submitted. All 18 runs and
6,048 hourly ledgers complete with zero mass error and no lost or unsupported
handoff mass. No adaptive controller exhausted its limits.

`evidence/cloud-results.json` retains every per-seed and three-seed-mean policy
comparison, hourly inventory curve, per-mesh fallback denominator and per-case
CPU/RSS measurement. Full moments, quantiles and existing tagged snapshots
remain in the raw logs. Greater export or faster flushing is not evidence of
improved observed accuracy. These reused sites, one phase and three seeds do
not calibrate environmental uncertainty or validate forecasts.

| Three-seed-mean inventory difference, averaged over 336 hourly samples | Richmond | Chipps |
| --- | ---: | ---: |
| Outside Gate: 1 cm versus legacy, absolute pp | 0.233266 | 0.000654 |
| Outside Gate: 1 mm versus legacy, absolute pp | 0.168840 | 0.000727 |
| Outside Gate: 1 mm versus 1 cm, absolute pp | 0.179666 | 0.000557 |
| San Pablo current inventory: 1 mm versus 1 cm, absolute pp | 0.342548 | 0.299314 |
| Suisun/Carquinez current inventory: 1 mm versus 1 cm, absolute pp | 0.097269 | 0.352187 |
| Mean paired CPU ratio: 1 cm / legacy | 19.168 | 18.922 |
| Mean paired CPU ratio: 1 mm / legacy | 22.250 | 23.387 |

The largest hourly outside-Gate difference between the two tolerances is
1.318359 pp at Richmond. Chipps' tiny outside-Gate differences have weak
diagnostic power: its largest three-seed-mean outside inventory is only
0.040690% of the release, and no Chipps parcel reaches the coastal mesh.
The regional inventory differences above are therefore important context.
This experiment does not fix or validate Chipps flushing against reality.

Boundary fallback is explicit: Bay attempts fall back about 0.194% at Richmond
and 1.95–1.98% at Chipps; Richmond coastal attempts fall back 7.61–7.96%.
Dry, missing-field and exhausted fallbacks are zero in this dataset. Absence
in these runs does not validate those events; manufactured regressions exercise
them. Per-case, per-mesh counts and denominators remain in the result JSON.

The retained fixed15/30 context verifies all 12 old specifications and all
105 forcing hashes against this cohort. Relative to retained fixed15, Richmond
outside-Gate mean absolute differences are 0.245231 pp for legacy60,
0.120278 pp for 1 cm and 0.181652 pp for 1 mm. The tighter tolerance is therefore
not uniformly closer to the stronger simple comparator. These are descriptive
post-outcome comparisons with another numerical solution, not an accuracy test;
fixed-step changes also change the stochastic draw sequence.

One-parcel restart runtimes amortize whole-mesh field preparation differently
from 4,096-parcel clouds. Dense-cloud CPU cost is a separate scaling result;
small-case elapsed time cannot establish production efficiency. Fixed 15-second
stepping is an important accuracy/cost comparator, and the raw restart receipt
retains its elapsed times as well as both adaptive policies'.
The existing full-cloud fixed15 runs took 115–123 seconds elapsed, while the
new adaptive cases used 518–666 CPU seconds. Historical elapsed times are
retained context rather than a controlled current CPU benchmark. The measured
19–23-fold cost against fresh legacy cases is sufficient to reject a production
default change in this study. A future optimization must retain the strict
coverage checks and prove behavior against the frozen scientific snapshot.

## Retained failures and reproduction

The first controlled-test attempt used ordinary tuple equality on states with
NaN exit times; it failed because NaN is unequal to itself. The corrected test
compares exact IEEE754 bits, including NaN payloads. The second attempt passed
all tests but failed four strict lint checks; those mechanical fixes and all
earlier source/log records remain. The first cloud attempt stopped before any
build or case because an optional timing utility was unavailable. A separate
Python child-resource wrapper replaces it; no model result was discarded.

The test/restart jobs use one CPU and 2 GiB, with fresh targets and one build
thread. The cloud controller is capped at three CPU equivalents, 6 GiB total,
zero swap and three serial native workers; each native case also has a 2-GiB
address-space cap and a 1,200-second timeout. No CFD allocation is changed.

With Python 3.12+, retain this directory structure and run:

```text
python tools/validation/particle_adaptive_step/reproduce.py NEW_DIRECTORY
```

The public reproducer verifies archive and individual member hashes, frozen
native source/compiled identities, exact legacy parity, complete ledgers, both
restart-reference comparisons and every cloud score. Archives stay below the
existing 8,000,000-byte web limit. It reproduces arithmetic from the recorded
native outputs; fresh native execution needs the separately hashed forcing
retained at `/srv/fdmr-compute/research/particle-adaptive-20261205k` and the
original `particle-timestep-20261205j` directory.
The successful public reproduction checks 735 archived files, nine native
source manifests and 24,021 scalar comparisons. Four raw-record archives and
one native-source archive each remain below the web cap. The 12 historical
context cases are reused records, not additional experiments.

Science stops after this bounded cloud stage. A full code/performance audit
and reconciliation of code and public mathematics/method documentation are
required before deployment. Enabling this experimental policy is a separate
decision; the default remains legacy.
