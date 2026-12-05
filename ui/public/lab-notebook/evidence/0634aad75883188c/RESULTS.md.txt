# Coastal current contest: restored coverage, unchanged need for better physics

The restored observation path works. It fills eight missing hours in the frozen
21 November–5 December model window, increasing matched current samples from
258,016 to 264,431 across 1,507 observed cells. That is an observation-coverage
improvement, not a model-skill improvement. The same existing coastal carrier
still loses to strong simple controls on the whole-window surface-current test.

The complete numerical result is `evidence/results.json`, SHA-256
`640370899f6b9ad965780f88c0f28f77cfe38e65f8700ce11e034168454929c2`.
The frozen protocol is `plan.json`, SHA-256
`2766074907746275362d3f62cd5360df2f3f43b37fdef45c07072a4a29fa79b7`.

## What was compared

The exact retained source fields and serialized coast geometry are unchanged.
The observation location is the original physical radar point, sampled through
its containing triangle. All compared models share the same time, location and
wet/finite mask. The primary view is the model's top 2 m; source top-level and
transported-depth panels are separately reported. Radar represents roughly the
upper metre, and WCOFS can assimilate related radar observations. These are
retrospective, already exposed dates, not an independent forecast contest.

Every original control statistic and support gate was reproduced: 16,848 scalar
checks, maximum absolute difference 2.84e-14. This includes all regional/block
panels, alternate time operators, raw WCOFS, existing carrier, zero and exact
24-hour observed persistence. The older labels `B4_held` and `B5_held` identify
inherited blocks; they do not make them unexposed holdouts today.

## Main results

Vector RMSE in m/s; lower is better. Rows within each support panel share exactly
the same observations. The persistence panel has fewer eligible point-hours and
must not be compared numerically with the all-model panel as though support were
identical.

| Cohort/support | Pairs | Hours | Raw WCOFS top 2 m | Existing carrier top 2 m | Zero | Observed 24 h repeat |
|---|---:|---:|---:|---:|---:|---:|
| Original observations, all models | 258,016 | 328 | 0.246919 | 0.246376 | 0.228959 | — |
| Restored provider, all models | 264,431 | 336 | 0.247620 | 0.246783 | 0.231297 | — |
| Original observations, repeat common | 182,723 | 314 | 0.233286 | 0.232303 | 0.216600 | 0.209277 |
| Restored provider, repeat common | 195,571 | 336 | 0.234868 | 0.233486 | 0.217901 | 0.207869 |

The restored whole-window existing carrier has about 6.7% higher RMSE than zero,
and about 12.3% higher RMSE than observed persistence on its own common support.
The existing correction slightly improves the whole-window top-2-m result versus
raw remapped WCOFS, but that is not enough to beat the simple baselines.

The regional picture matters. On restored observations the existing carrier's
whole-window RMSE is 0.199679 near Pacifica/Half Moon Bay, 0.218943 along the north
coast, and 0.277710 on the outer shelf; zero gives 0.198775, 0.212369 and 0.245437
respectively. In the final two-day block the aggregate existing carrier beats
zero (0.209931 versus 0.245489), while Pacifica/Half Moon Bay is substantially
worse (0.229146 versus 0.165570). All harms remain in the result file.

**The coastal mesh does not own the declared near-Gate region. This is not a
radar-data gap.** An explicit check before containment found 17,755 finite radar
vectors across 59 locations and all 336 hours in that geographic box. Every one
lies inside the serialized **Bay** mesh; the coastal mesh contains zero grid
locations there. `evidence/near-gate-ownership.json` records the raw and per-mesh
counts and exact geometry identities. Consequently this coastal-only contest
does not validate currents immediately outside the Golden Gate or establish
local flushing accuracy. A separately declared Bay-owned comparison is needed;
absence from the coastal panel cannot be interpreted as absent observations.

The fixed clock sensitivity is small relative to the main deficit. On the same
192,802 restored adjacent-supported pairs, existing-carrier RMSE is 0.234634
instantaneously, 0.233596 for a centered-hour mean, and 0.235737 for a preceding-hour
mean. No clock convention was selected for better outcomes. Transported-depth
RMSE is 0.240801 on the full restored support; that lower value must not be read
as stronger physical surface validation because its depth operator differs.

## Freshness and provider continuity

A new provider-specific cold cache exercised the actual configured 384-hour
acquisition path. Sixteen NCSS replies returned 382 consecutive hours, 380,569
finite vectors, through 5 December 20:00 UTC. The last vector was 2.41 hours old
at retrieval; the final two requested hours were unavailable and explicitly
reported. Acquisition took 48.8 s wall time, 2.309 CPU s and about 180 MiB peak
memory. HDOP and contributing site/radial arrays were retained, without adding a
score-selected quality threshold or claiming full QARTOD certification.

On the 328 original hours, finite observation masks agree exactly with the old
provider. Maximum vector difference is 8.43e-8 m/s and RMS difference 1.09e-8 m/s,
consistent with precision-level decoding differences. The provider histories
were kept separate. The new eight matched hours are additional historical
coverage. The 21 radar hours after the frozen model cutoff are coverage only:
there is no declared later complete transformed source/issue archive for a
matched independent event. Raw forecast files alone do not establish issue-time
availability for every transformed field.

## Preserved problems and decisions

The first new scorer cropped observations to the model window before constructing
the 24-hour-repeat control. That unnecessarily lost available observations from
the previous day. `controls-n1` and its source/logs remain preserved; its restored
persistence panels are superseded by `controls-n2`. The primary raw/control/zero
panels and original-control parity were unaffected. The correction computes
exact persistence on the complete acquired clock before cropping, with a
regression for the first model hour. `operational-amendment.json` records this.

Candidate scoring remains subject to full physical gates and an independent
sampler check. A failed conservation/smoothness candidate is not admitted merely
to obtain a favorable radar or dye score. No radar parameters were fitted, and
this study changes no production model or deployment.

The subsequent cubic streamfunction attempt produced a field whose returned
coefficients pass an independent physical postmortem at all 1,345 declared times,
in float64 and separately decoded endpoint/bubble form. Its construction still
failed: 17 of 336 interval solves returned `AlmostSolved`; a separately declared
tighter-refinement diagnostic left 13 of those 17 unresolved. No candidate radar
or dye score was therefore calculated. `score_candidate.py` and its frozen
contract are prepared conditional infrastructure, not evidence of improved skill.

An exact interval certificate checks all 753,648 cell intervals in that original
returned field. The largest added cell volume is 1.048e-7 m³ per hour, a normalized
rate below 2.355e-17 m/s. The divergence-free addition therefore preserves the raw
continuity residual to floating-point precision; it avoids the existing coastal
correction's roughly 8.3-fold increase in near-join residual RMS. This is a
physical consistency result from a non-admitted field. The raw residual, raw land
leakage, omitted deep vertical exchange and absence of observational validation
remain limitations. The complete physical evidence belongs to the separate
cubic postmortem package, not the six control-study archives below.

A separate independent review in `independent_budget.py` confirms the water-budget
study's calculations for all 2,243 triangles and 336 intervals in both branches,
including all 43 seam cells. It uses Cartesian polynomial fits and exact time
coefficients, without importing the producer ledger. Maximum residual difference
is 2.34e-17 m/s. The existing correction's seam-cell residual RMS is 0.00293441 m/s
versus raw 0.000352590 m/s, about 8.3 times higher. This measures consistency of
the retained carrier and level, not observed ocean volume or literal water-level
drift. Capped deep cells lack a modeled vertical-exchange budget. Adding a
divergence-free streamfunction cannot remove an existing cell continuity error.

## Reproduction and evidence

The final bundle is `evidence/manifest.json` plus six `matched-evidence-*.tar.gz`
files, 33.37 MB total archives, each below the notebook's 8,000,000-byte limit.
It keeps one exact model vector per scored location/time, separate old/new
observations and masks, all raw radar replies and the full normalized observation
history. Duplicate and unsupported model values were removed without changing
any score. The original 186 MB full bundle remains immutable on compute; its
manifest is retained as `prior-full-bundle-manifest.json` for provenance, not as a
claim that those superseded archive files are included here.

Extract all six archives into one empty directory, copy the downloaded current
`manifest.json` into that directory, and run:

```sh
python source/tools/validation/coastal_current_contest/reproduce.py .
```

Python 3.11+, NumPy and SciPy are required. This reads no network, native model,
or original large source fields. It verifies all 80 payload hashes, recomputes
all 33,696 score/support scalars (maximum difference 1.42e-14 in the initial
receipt and 2.84e-14 in the independent root rerun), and decodes all
16 raw provider responses exactly, including quality arrays. It reproduces
published score arithmetic and radar parsing, not the original model-field
transformation or a forecast issuance record. An independent reviewer additionally
checked 18,720 count/RMSE/bias/speed-error values using separate arithmetic, with
maximum difference 5.55e-17; that review explicitly excludes correlations and
direction metrics.

The compute root is
`/srv/fdmr-compute/research/coastal-current-contest-20261205n`. Jobs stayed within
2 CPUs/5 GiB, one numerical thread and no swap under the shared research slice.
The first acquisition and control run used just 1 CPU/3 GiB while another audit
ran. Six focused scientific-support regressions and Ruff pass.
