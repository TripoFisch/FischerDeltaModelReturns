# A conservative coastal candidate still misses the current target

The new cubic correction passes its numerical construction, physical bounds and
independent implementation checks. It slightly worsens the matched coastal radar
scores, so **both late aggregate acceptance screens fail. No candidate dye run or
production promotion follows.** Physics and predictive skill remain separate claims.

## Fixed comparison

The canonical solver protocol, candidate inventory and unchanged observation
contract were frozen before candidate scoring. The 337 original hourly knots,
serialized geometry, radar positions, wet masks, regional/time blocks, surface
2 m primary operator, top-level/depth-mean diagnostics and exact observed 24-hour
repeat remain unchanged. Every candidate uses raw remapped WCOFS plus the true
quadratic transport `rot(grad cubic_psi)/H`; no nodal velocity projection is used.
Time means integrate the same physical field. Candidate parameters were not fit
to radar, and no observations are dropped to improve a score.

The original 258,016-pair legacy and 264,431-pair restored observation cohorts are
kept separate. Previously exposed B4/B5 names are historical labels, not new
independent holdouts. The result is retrospective skill, not an as-issued forecast.

## What changed in the scores

On all 264,431 restored pairs across 336 hours and 1,507 observed coastal cells:

| Surface 2 m branch | Vector RMSE (m/s) |
| --- | ---: |
| Zero current | 0.231297 |
| Existing coastal correction | 0.246783 |
| Raw remapped WCOFS | 0.247620 |
| New conservative cubic candidate | 0.248028 |

The candidate is about 0.504% worse than the existing correction. On the fixed
late aggregate screens, restored B4 changes from 0.239004 to 0.239888 m/s
(+0.370252%), and B5 from 0.209931 to 0.210181 (+0.119055%). Both require no
increase and fail. Legacy B4/B5 likewise worsen +0.370252%/+0.267067%.
Regional screens allow at most 5% harm and pass, but retain the harms: restored
B4 Pacifica worsens 2.742816%; B5 Pacifica improves 0.110029%. These small local
gains do not erase the failed aggregate gates. Every block, region, operator and
separate persistence-common panel is retained in results.json.

## What is physically and computationally established

All 673 producer construction tasks pass. Independent original-matrix KKT
recomputation covers the 17 original failures; the fresh development cohort is
separately checked. Independent checks bind all 673 packed-to-task identities
and all 1,345 physical times in float64 and decoded high/low float32 forms.
The separate
additive budget certificate checks 753,648 interval-cell volumes: maximum
absolute added volume is 1.05e-7 m³, maximum added rate 2.39e-17 m/s. This restores
the raw field's residual to roundoff, rather than claiming the raw budget closes.
The raw near-join RMS residual remains 0.000352590 m/s; the old correction's is
0.002934408 m/s. The cubic-numerics notebook contains the full physical evidence.

Only an archived research source copy receives the native cubic module. It
samples the true field in legacy/adaptive particle paths, all views, reverse
transport and field lifecycle; it rejects missing support. Production crates
are unchanged. All 117 compute-crate tests, three harness tests and strict Clippy
pass. Eight fresh unchanged dye controls reproduce every retained hourly row
and tagged support history exactly. These are controls, not candidate dye runs.

An explicitly authorized implementation diagnostic compares 5,771,760 native
point samples against an independent Cartesian polynomial oracle. Maximum
east/north/depth discrepancies are 1.59e-15 m/s, 1.67e-15 m/s and 2.85e-14 m,
below the unchanged 1e-9 limit. It includes every triangle at the declared
development times, a fixed mesh subset at all physical times, and every radar
location/hour. This establishes representation fidelity; it is not evidence
that the candidate matches the ocean better.

## Evidence and reproduction

The new bundle contains 128 payloads in eight archives totaling 45.54 MB. New
sampled transport additions and scores account for 47.93 MB uncompressed; methods,
native source/history, logs and independent review account for approximately
2.57 MB. Unchanged controls and cubic construction arrays are referenced rather
than duplicated. Each downloadable file is below 8,000,000 bytes.

1. Download this entry's manifest.json and all eight candidate-evidence archives;
   extract them into an empty `candidate` directory and put the manifest there.
2. Download the original coastal-current-contest-20261205 entry's manifest and
   all six matched-evidence archives; extract into a separate `controls`
   directory and put that manifest there.
3. With Python 3.11+, NumPy and SciPy, run
   `python candidate/source/tools/validation/coastal_current_contest/reproduce_candidate.py candidate controls`.

No network, native binary or original large source fields are needed for score
reproduction. A fresh extraction verifies all 14 archives and 208 payloads, then
reproduces 47,520 candidate/control score scalars exactly and preserves every
failed screen. An independent direct-arithmetic audit checks 25,696 values to
5.56e-17 plus 33,696 unchanged-control values to 1.43e-14. Its subset excludes
correlation/direction formulas and does not independently derive added vectors.

The native archive includes the exact base source, patch, harness, tests, build
failures and final receipts. The generated FDFs and 138 MB native query output
remain hash-bound on compute. Public receipts alone do not independently repeat
all 5.77 million native queries without those original inputs. Manufactured
native tests can be rebuilt from the included research source and patch.

After execution, 13 current helper files received a readability-formatting pass.
The editorial receipt proves identical Python ASTs before and after; exact
executed source archives remain immutable. Strict Ruff F/E9 checks and all 27
current-contest regression tests pass on the final helpers.

## Limits and next decision

Radar samples surface water while model 2 m/top/depth-mean views differ; WCOFS
may assimilate related radar. Near-Gate zero coast-owned pairs are an ownership
mask: that water and its observations belong to the Bay mesh, not a radar outage.
This candidate does not fix Bay-owned nearshore velocity, raw-source transport
errors or absolute water-budget residuals. Preserve this rejected observation
result, improve the Bay/nearshore representation using independent evidence,
and require a new frozen evaluation before another promotion decision. Faster
flushing was never a success criterion.
