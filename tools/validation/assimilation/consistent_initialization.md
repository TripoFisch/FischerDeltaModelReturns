# Consistent constituent warmup and EC-observation initialization

This fixed comparison carries the conservative conductance proxy κ through
the historical warmup and uses an explicit EC observation operator for the
origin analysis. It preserves the previous conversion, geometry, dispersion,
water, boundaries, gauge selection and analysis settings. The
[plan](consistent_plan.json) fixes all four windows before their new scores.
Every window has now been used in previous experiments, including Oct18.

All four cases completed and passed their declared physical and parity checks.
**Full κ warmup worsens the free forecast in every window.** With initialization,
absolute error improves in two windows and worsens in two against the previous
κ treatment; relative error worsens in all four. Numerical consistency is a
useful foundation, but this experiment does not justify a production change.

## Results across all fixed windows

Entries below are **absolute MAE in µS/cm / relative MAE in percent**, computed
from matched daily mean EC at the eight fixed withheld stations. There are
110 covered station-days in the November 17 case and 112 in each other case.
All six branches use identical masks; missing days are not filled or replaced.
The [compact results](consistent_results.json) retain station/day scores,
quarter-hour scores, coverage, all four contrast families and physical audits.

| Origin, 2026; following 14 days | Original EC free | κ converted at origin, free | κ through warmup, free |
|---|---:|---:|---:|
| November 17 | 523.133 / 18.0622% | 511.422 / 18.5936% | 531.215 / 24.4965% |
| October 3 | 827.922 / 30.9560% | 868.617 / 34.1921% | 979.861 / 44.0120% |
| November 2 | 610.151 / 23.0593% | 668.037 / 25.6219% | 791.941 / 35.9641% |
| October 18 | 591.128 / 15.1916% | 604.836 / 16.8873% | 693.041 / 26.1730% |

| Origin | Original EC initialized | κ converted at origin, initialized | Consistent κ warmup and initialization |
|---|---:|---:|---:|
| November 17 | 538.757 / 12.8477% | 509.401 / 12.4485% | 501.738 / 12.6084% |
| October 3 | 626.952 / 15.2301% | 638.851 / 16.9490% | 642.191 / 17.5845% |
| November 2 | 514.468 / 13.7384% | 574.733 / 16.2727% | 585.838 / 17.9267% |
| October 18 | 581.549 / 10.9361% | 559.981 / 11.4384% | 557.825 / 12.7919% |

Against the earlier initialized κ branch, the new initialized absolute error
changes by −1.50%, +0.52%, +1.93% and −0.39%, respectively. Relative error changes
by +1.28%, +3.75%, +10.16% and +11.83%. Compared with its own fully warmed free
background, the EC-coordinate analysis reduces both errors in every window.
That benefit does not erase the deterioration of the background itself.

![All six branches across four windows](consistent_initialization.png)

The regional pattern remains important. The following table gives percent
changes in initialized daily absolute MAE **against original initialized EC**;
positive values mean deterioration. Relative station errors and lead-day
details are retained in the results rather than hidden behind this table.

| Withheld station | Nov 17 | Oct 3 | Nov 2 | Oct 18 |
|---|---:|---:|---:|---:|
| Old River at Bacon Island | −3.4% | +64.1% | +60.6% | +88.7% |
| Middle River at Middle River | +21.6% | +26.6% | +44.7% | +24.4% |
| San Joaquin River at Prisoners Point | +6.9% | −29.0% | +30.8% | +36.4% |
| Sacramento River at Port Chicago | −6.6% | −6.2% | −6.3% | −5.7% |
| Sacramento River at Collinsville | −11.3% | −3.5% | +44.6% | −24.9% |
| Sacramento River at Emmaton | +45.6% | +23.5% | +26.3% | +43.3% |
| San Joaquin River at Antioch | −10.6% | +27.3% | +31.9% | +19.4% |
| San Joaquin River at Jersey Point | −15.4% | −11.3% | +45.5% | −29.4% |

Port Chicago improves in every window while Middle River and Emmaton worsen
in every window. A better aggregate coastal score cannot stand in for a better
Delta model. This is compatible with compensating errors in the original
EC-calibrated chemistry, boundaries or dispersion, but it does not identify
which is responsible. Those terms need independent checks before retuning.
The tested implementation remains a reusable research option; neither the
empirical chemistry relation nor forecast superiority has been established.

## Warmup and grid transfer

The source QUAL clock was read directly: **August 4, 2026 at 08:00 UTC**, with
zero initial EC. Each case independently carries κ on archived HYDRO until
seven days before its origin, transfers κ inventory to the expanded grid,
then uses seven days of our own solver's water. This is a mixed-hydraulics
warmup. It does not establish own-solver behavior throughout the August-to-
November history.

The transfer preserves each common channel's inventory by overlapping old and
new cells, and preserves each common pool's inventory under changed volumes
and ordering. Added river and initially wet ground inventories are explicitly
recorded additions. The transfer rejects a global residual larger than its
existing relative tolerance of 1e-11. Each result retains common, river,
ground, final and unaccounted inventories separately.

## The observation and analysis coordinates

For a gauge inside a channel, the observation operator is
`EC = inverse_kappa(interpolate_kappa(state))`. Each modeled reading is converted
to EC before taking the matched 25-hour arithmetic mean. Inverting a mean κ,
or interpolating inverse-converted cells, gives a different result; regression
tests explicitly demonstrate both nonlinear differences.

Measured observations remain EC. The existing heuristic optimal-interpolation
analysis retains its log excess-EC coordinate, base of 100 µS/cm, error ratio
0.25, 10 km covariance length, factor-three limit and coverage threshold. The
spatial increment multiplies the cells', nodes' and pools' excess EC, then
those updated states are converted back into κ. Ground has no direct analysis
increment. This is an **EC-coordinate heuristic OI**; a κ-space observation
likelihood or transformed noise model is not asserted.

The actual κ-volume change is recorded as the analysis addition to the carried
quantity. The EC-equivalent inventory change is reported separately. Neither
inventory is kilograms of dissolved salt. Missing or inactive observations
leave the original state bytes unchanged, and no post-origin measurement can
enter this analysis.

## What the comparisons isolate

`consistent_free` versus the previous `kappa_free` isolates replacing the EC
warmup and transfer with a full κ warmup and transfer. Both then use κ on the
same post-origin own water.

`consistent_once` versus `consistent_free` measures initialization on that
same fully warmed background. Comparing `consistent_once` with the previous
`kappa_once` includes both the warmup change and the resulting change in
background-dependent EC innovations. It is not a gain-only comparison.

All four earlier branches remain available: original EC free/initialized and
κ converted at origin free/initialized. Their arrays are reused after checking
hashes, timestamps, station order and identical verification observations.
Original own-water and EC-origin state hashes are independently reproduced.
The two new branches retain all eight fixed withheld gauges, station/day and
quarter-hour scores, coverage and every deterioration. A failed case remains
visible and uninterpretable; other fixed cases continue without retuning.

## Numerical checks and limits

Six native fixtures cover the nonlinear observation operator and temporal mean,
unchanged EC base/gain semantics, causal and no-op analyses, actual κ analysis
inventory, conservative remeshing and reordered pools, and added wet-ground
inventory. The forecast uses the previous independent substep flux auditor.
The suite checks historical and own-water warmup budgets, the analysis counter
and each forecast's independent inventory residual before interpreting scores.

All six native fixtures passed. Across the four cases, the largest absolute
inventory residual divided by throughput was 5.47×10⁻¹⁰ for archived warmup,
2.41×10⁻⁸ for the own-water week including analysis, and 1.70×10⁻⁹ for the
independent forecast flux audit. All are below the fixed 10⁻⁶ gate. Grid-transfer
residuals range from −0.002872 to +0.000233 κ-volume units against common
inventories of 1.24–1.55×10¹³; added river inventories are explicit, never
misclassified as conservation error. Every forecast's water residual is also
retained separately from its constituent residual.

The origin analyses use 34, 32, 33 and 33 gauges, respectively. Their actual
inventory changes are below; negative values mean removal. Units are µS/cm·m³ for the respective
conductance proxy, **not kg of salt**, and the two columns are not interchangeable.

| Origin | Added κ-volume | Added EC-equivalent volume |
|---|---:|---:|
| November 17 | −7.997209×10¹¹ | −6.291064×10¹¹ |
| October 3 | −9.929886×10¹¹ | −7.989994×10¹¹ |
| November 2 | −2.248647×10¹¹ | −2.089452×10¹¹ |
| October 18 | −8.578755×10¹¹ | −6.764095×10¹¹ |

The [execution receipt](consistent_receipt.json) retains each case's common,
new-river, ground and final transfer inventories, raw result/trajectory hashes,
source closure, source-code hashes, all budgets, test output and effective
runtime limits. All 3,099 ground cells remain dry in all four own-water windows;
the zero ground inventory does not demonstrate correct flood-salt exchange.

An [independent reconstruction](consistent_independent_review.json) checked
49,056 scalar metrics over 446 unique withheld station-days, with a maximum
difference of 1.14×10⁻¹³. All six branches have identical masks and all 28
retained reference arrays match exactly. The review also checked the recorded
transfer, analysis and budget identities; it did not rerun the native solver.

The chemistry relation and dilute-water bridge are unchanged from the
[previous study](transport_followup.md). Their empirical source-chemistry
uncertainty remains. Boundary forcing mixes measured, estimated and reference
terms from the frozen archive; verification observations are latest revisions.
These conditional replays do not establish as-issued 14-day forecast skill.
Original EC-calibrated dispersion, old geometry, depth averaging and prescribed
drainage remain limitations. Modeled ground wetness is reported separately from
observed inundation.

## Reproduce

Use the same immutable source closure and Linux native runtime. Tests are quick;
the scientific suite needs the reserved research slot. Its declared envelope is
one CPU and 8 GiB, with an explicit oneshot startup timeout of 40 minutes. For a
systemd `Type=oneshot` service, `TimeoutStartSec` covers the running command;
`RuntimeMaxSec` is not the appropriate execution limit, as documented in
[systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html#RuntimeMaxSec=).
The completed suite used 1,321.822 CPU seconds, 22 minutes 2 seconds elapsed,
and 1,203,011,584 bytes peak memory. The original timeout was not extended.
The storage task yielded its preparation gap, so this suite ran after runoff
and before the brief storage score; it released the research slot afterward.

```sh
python -m pytest python/tests/test_consistent_initialization.py -q -p no:cacheprovider
python tools/validation/assimilation/consistent_suite.py \
  tools/validation/assimilation/consistent_plan.json \
  /srv/fdmr-compute/salinity/frozen-20261204 \
  /srv/fdmr-compute/salinity/kappa-20261204 OUTPUT_DIRECTORY
python tools/validation/assimilation/consistent_summary.py \
  --directory OUTPUT_DIRECTORY \
  --results tools/validation/assimilation/consistent_results.json \
  --figure tools/validation/assimilation/consistent_initialization.png
```

The plot can be regenerated solely from the compact results by omitting
`--directory` from the last command. The original four-event artifacts are
unchanged. No production constituent, assimilation, forcing or native package
is modified by this research.
