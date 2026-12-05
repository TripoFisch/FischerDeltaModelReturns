# Gravity drainage and delayed return: retain the physics, resolve the water's fate

This experiment adds continuous gravity drainage above mapped field capacity and
a mass-balanced delayed return store. The equations and accounting pass independent
checks. The declared primary case improves the newly scored February 2026 month,
but its assumption that all soil drainage returns to the gauge produces too much
water and worsens the January and November comparisons. **Retain the reusable
research kernel; do not switch production runoff to these return-flow settings.**

The earlier [static-storage experiment](../runoff_storage/README.md) is unchanged.
Its CN, static-storage, persistence, time and observation arrays are pointwise
identical in all five repeated comparisons. The [plan](plan.json) was frozen
before any drainage scores and before fetching the additional February gauge
observations. No case was selected or coefficient adjusted after outcomes.

## What actually improves

RMSE in m³/s on identical valid hours within each row. “Drain only” exports the
modeled soil drainage explicitly, retaining the earlier constant baseline as an
external boundary. “Drain + return” is the preregistered representative-conductivity,
slow-return, unknown-area-CN case; it replaces the fixed baseline with an initialized
reservoir, without adding both.

| Observed forcing and window | Hours | Current CN | Static storage | Drain only | Drain + return | Persistence |
|---|---:|---:|---:|---:|---:|---:|
| Nov 18–23, Stage IV | 73/120 | 62.635 | 13.396 | 13.278 | 30.007 | **1.583** |
| Nov 18–23, native MRMS | 73/120 | 68.152 | 16.942 | 14.885 | 31.122 | **1.583** |
| Nov 29–Dec 3, Stage IV | 91/91 | 3.168 | 0.650 | 0.650 | 3.367 | **0.086** |
| Nov 29–Dec 3, native MRMS | 91/91 | 4.710 | 1.014 | 1.011 | 4.006 | **0.086** |
| January 2026, gridMET | 743/744 | 29.256 | 10.873 | **10.863** | 13.121 | 18.213 |
| February 2026, gridMET | 672/672 | 47.877 | 16.524 | 16.626 | **13.827** | 26.799 |

The two November forcing products describe the same two events. The second
event excludes five requested hours because PET was unavailable; all cases use
the same shortened interval. Raw NWM is available for those 91 hours, RMSE 0.441,
beating both soil cases but losing to persistence. Its strict storm-anomaly
comparison has only 56 common hours, where NWM's storm component is effectively
zero. There is no archived NWM comparison for January, February or the first
November event; eight empty cohorts remain explicitly empty.

February is the useful positive result. Relative to static storage, the primary
reduces RMSE **16.3%**, moves the peak from **25 hours early to 7 hours early**, and
moves the half-recession point from 8 hours early to 3 hours early. But MAE
slightly worsens, **7.17 → 7.40 m³/s**, the predicted peak remains low,
**86.04 versus 145.41 m³/s**, and total covered volume overshoots,
**37.20 versus 29.52 million m³** (+26.0%). The month-end tail is excessive.
January and February use daily gridMET rainfall distributed uniformly within
each day. The peak-time improvement is valid within that reconstruction; it
does not establish accurate subdaily rainfall timing or forecast skill.

January's primary RMSE worsens **20.7%** relative to static storage. Its volume is
**49.83 versus 23.06 million m³** (+116.1%), compared with static storage's 14.88.
November's return-water errors also worsen substantially. These negative results
are why February's improvement does not establish a transferable parameter set.
January/November timing remains censored by a missing observation hour, larger
gaps, or tied observed peaks. Only February has a complete, identifiable timing
comparison here.

![January and February discharge and matched cumulative volume](drainage-comparison.png)

All 36 drainage sensitivities are retained in [the original result](results/primary.json).
All beat CN RMSE in both January and February, but only 3/36 beat static storage
in January and 4/36 in February. They are structural sensitivities, not a
probability distribution. No “best” combination is promoted.

## What the missing soil coverage actually contains

The audit uses the same actual 210 catchment sample points, 96 SSURGO mapunits,
official component percentages and 842.9 km² area. It improves the description
of missing coverage; it does **not** invent hydraulic parameters for that area.

| Unsupported component class | Fraction of whole catchment |
|---|---:|
| Exposed rock: outcrop, rockland, limestone and serpentine | 14.362% |
| Named soils without a usable surface profile | 2.481% |
| Unnamed components | 1.829% |
| Water | 1.457% |
| Mined land | 1.233% |
| Riverwash | 0.095% |
| **Total unsupported** | **21.457%** |

Of the whole catchment, 16.433% is in unsupported components with no horizon
rows at all. Separately, 4.181% has a usable profile truncated before its nominal
depth limit. The [full category/component audit](results/analysis.json) retains
these distinctions. A [descriptive audit correction](results/coverage-audit-correction.json)
changed the no-horizon count from 16.362% to 16.433%: component names can repeat,
so horizon ownership must use unique SSURGO component keys. Original compute
bytes retain the old descriptive count; profiles, category weights, forecasts,
scores and water balances are unaffected. The preparation helper and regression
test now use component keys. [NRCS miscellaneous-area definitions](https://directives.nrcs.usda.gov/sites/default/files2/1718050759/Part%20627%20Subpart%20B%20%E2%80%93%20Exhibits.pdf)
describe mapping classes, not directly connected imperviousness. In particular,
[fractured bedrock can conduct and store water](https://pubs.usgs.gov/ha/ha730/ch_i/I-text.html).
Rock outcrop cannot simply be made 100% runoff. Water and mined land need outlet,
storage and connectivity information. No correctly matched imperviousness layer
or fractured-rock conductivity was obtained. The earlier wrong-area StreamCat
product remains rejected.

The primary keeps unchanged CN on unsupported area; zero and all-rain runoff
are separate explicit bounds. Unknown retained/lost water is never relabeled as
measured soil water or groundwater recharge.

## The new calculation and its assumptions

For each supported soil profile, let `S` be water above wilting, `F` its mapped
field-capacity storage and `C` its mapped saturation storage. The new law is:

```text
drainage = Ks × max(S − F, 0) / (C − F)
dS/dt = rain − actual ET − drainage − surface overflow
```

The solver integrates each constant-forcing hour analytically across field
capacity, saturation and exhaustion. Dry weather now drains the upper soil
zone; water below field capacity is removed by ET alone. Overflow and ET obey
storage bounds. There is no storm reset. This is a transparent linear
drainable-zone approximation motivated by [HEC soil-moisture accounting](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/soil-moisture-accounting-loss-model),
using the previous mapped depths/water fractions and low/representative/high
conductivity. It is neither Richards flow nor a complete HEC SMA implementation.
It retains the earlier deficit-style unlimited infiltration into unfilled
storage; capillary/infiltration-front physics remain unresolved.

Drainage is either exported explicitly or enters `dG/dt = recharge − G/tau`.
The reservoir is solved exactly for uniform hourly recharge and cannot return
more than recharge plus its initial water. The [HEC typical recession values](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/baseflow/recession-model)
provide independent daily ratios 0.8, 0.9 and 0.95, corresponding to time constants
107.6, 227.8 and 467.9 hours. These are generic interflow/groundwater priors,
**not locally identified coefficients**. We use their timescales with a
[conservative reservoir](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/baseflow/linear-reservoir-model),
not the event-reset recession method that can generate unaccounted water.

Each evaluation initializes its reservoir as pre-origin flow times `tau`.
This is declared inferred storage, not measured aquifer water. Soil state carries
through the prior weather initialization, but groundwater is initialized
separately for each evaluation. January and February are therefore separate
initialized comparisons, not one closed two-month groundwater replay. All-return
cases have no extra constant base flow. Missing operational inputs can contaminate
even that initial flow estimate.

That operational caveat is material: [the Lake Amador audit](../runoff_operations/README.md)
documents regulation over about 17.94% of the gauge catchment, seasonal storage,
irrigation and Pardee imports. The new experiment does not supply an actual
reservoir release/diversion/storage history. We deliberately did **not** fit a
“groundwater recession” to regulated Dry Creek and call it soil truth. Historical
monthly means and a December 1 storage report are not substituted for missing
event observations.

## Evidence, reproduction and incorporation

The CT100 run used **1.172 CPU seconds and 30.68 MB peak memory**, with one CPU,
8 GiB and a ten-minute limit. The standard research worker was restored; weather
capacity and the live model were untouched. The [receipt](results/receipt.json)
records exact plan, code, input and output hashes.

Eleven new tests cover dry drainage, saturated overflow, ET exhaustion, exact
time-subdivision invariance, conservative delayed return, invalid inputs and
independence from future gauge truth; all 19 tests with the previous storage
suite pass. A separate [100-case numerical ODE check](results/independent-ode-review.json)
agrees within 2.59×10⁻⁸ mm. [Independent score analysis](results/analysis.json)
reproduces 1,644 metric values, raw-quality aggregation and all masks; a second
[analytical/metric review](results/independent-score-review.json) also passes.
Evaluation soil-plus-reservoir balances close within 2×10⁻¹³ mm. This verifies
the stated equations, not the unobserved watershed processes.

From the repository root:

```sh
python -c "import gzip,pathlib; pathlib.Path('drainage-inputs.json').write_bytes(gzip.decompress(pathlib.Path('tools/validation/runoff_drainage/results/inputs.json.gz').read_bytes()))"
python tools/validation/runoff_drainage/run.py drainage-inputs.json tools/validation/runoff_drainage/plan.json NEW_OUTPUT_DIRECTORY
```

[Source receipts](results/source-manifest.json) identify the new February gauge
acquisition and the reused soil/weather archive. Exact compressed inputs permit
offline reproduction. Large trajectories and raw sources are retained on compute
and in local experiment outputs. All weather is observed/revised forcing; no
as-issued forecast or operational 14-day skill is claimed.

Incorporate the tested kernel as a research component now, keeping conservation
and state correctness separate from skill selection. Before operational use,
constrain which drainage reaches the creek, which remains in deeper storage or
leaves the basin, and the reservoir/import/diversion boundaries. Retain the
November dry-season failures as acceptance tests alongside the February timing
gain; choosing only the wet-month result would hide the unresolved physics.
