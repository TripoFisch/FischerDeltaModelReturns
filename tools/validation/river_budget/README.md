# Sacramento covered water budgets and tributary transit

The follow-up [Freeport diagnosis](FREEPORT_DIAGNOSIS.md) isolates the local
reach using measured Verona flow, separates American gauge offsets from
wave/material timing, and reconciles adjacent budgets on one common mask.
It preserves all original experiments below and makes no production change.

This extends the frozen April 2026 operations diagnostic without replacing
its archived results or changing production river physics. It answers two
different questions:

1. Over intervals with measurements at every included boundary, how much
   water enters and leaves each of five Sacramento control volumes?
2. On identical downstream observation samples, does adding explicit
   Feather, Bear and American travel time improve the conditional hydrograph?

The forcing includes actual future releases and tributary flows. These are
**conditional physical comparisons**, not forecasts with information available
at an April issue time. No best-performing scenario is selected for production.

## Reproduce on frozen inputs

```sh
python tools/validation/river_budget/run.py REGION DATA OUTPUT \
  --transit-plan tools/validation/river_budget/transit_plan.toml \
  --element-m 1000
```

`OUTPUT` must be new. `REGION/river.json` must match the frozen
`DATA/river_geometry.json`. In addition to the seven files required by the
[original diagnostic](../river_operations/README.md), this version requires:

- `bear/discharge.csv` and `freeport_net/discharge.csv`, preserving the raw
  USGS estimated flags that the observation database's approval field lacks;
- `tributary_measurements.json`, containing the frozen historical measurements
  and receipt/source provenance required by the transit plan.

The raw filtered-Freeport CSV can be reconstructed from the original frozen
provider response; doing so must preserve and identify those source bytes,
not refresh the observations from a current API. Work on a new complete
dataset directory and retain the original April input set unchanged.

The output contains `results.json` and `trajectories.npz`. The report includes
input and code hashes, the plan hash, source quality, derived delays and proxy
assumptions, every reach ledger, and every gauge/case/window score. Inputs are
read as immutable SQLite snapshots and rehashed after execution.

## What the water ledger means

The five mainstem reaches are Keswick–Bend, Bend–Colusa, Colusa–Wilkins,
Wilkins–Verona and Verona–Freeport. Each control volume also includes the
tributary channel between its measured gauge and its Sacramento confluence.
That makes simultaneous gauge flows legitimate accounting boundaries; the
tributary channel's changing storage remains part of the unresolved residual.

Every measured input and output is integrated over **the same covered time
intervals**, using the union of source times and piecewise-linear interpolation
only inside valid native intervals. Missing values, estimated USGS values,
missing native steps and unsupported window edges are excluded from all
boundary totals together. A lack of common coverage produces null volumes,
not a closed zero budget. Provisional observations remain identified measured
inputs; their revisions and measurement uncertainty are not eliminated.

The reported residual is measured inflow minus measured outflow. A positive
value can represent storage gain, unmeasured withdrawals, or measurement
error; a negative value can represent storage release or missing inflow.
The calculation never labels this residual as a measured diversion or fits
it back into the routing model. No travel-time shift is applied to this
same-clock conservation calculation.

Missing terms stay explicit. Mill Creek is omitted because its managed
branch/diversion topology and mapped mouth remain unresolved. Lower Feather
FSB already includes Yuba; adding Yuba or upstream Feather releases again
would double-count water. Bear enters separately below FSB. Bypasses,
diversions, returns, smaller inflows and storage remain incomplete, so the
ledger reports **budget unresolved** even when its numerical residual is small.

## What the travel comparison means

The transit plan declares four paths: FSB to the Bear confluence, Bear gauge
to Feather, the lower Feather to Sacramento, and Fair Oaks to Sacramento.
The historical Gridley measurements are an **old upstream geometry proxy**;
they do not establish contemporary lower-Feather cross sections. Its vintage,
transfer distances and flow-range extrapolation checks remain in the result.

The four cases are zero tributary transit and historical-proxy wave speeds
at one-half, one and twice the declared central relation. The cases are
prespecified sensitivity tests, not calibrated probabilities or measured
travel-time bounds. The same existing mainstem lag calculation is used in
every case. Upper tributaries retain their unresolved zero transit in all
comparators. Pure translation models neither attenuation nor backwater,
and hydraulic wave timing does not calibrate contaminant advection or dispersion.

Each gauge/window uses one matched observation cohort across persistence,
release-only routes and every transit case. RMSE, MAE, bias, NSE, identified
crest/recession timing and covered excess volumes are reported together.
Timing remains null when support cannot identify it. The filtered Freeport
series is scored separately; no equivalent provider tidal filter is claimed
for the model's non-tidal routes. It uses its own hourly pre-origin baseline
for persistence, route offsets and timing thresholds, rather than inheriting
the instantaneous Freeport baseline.

The stricter quality and missing-step policy can change the cohort compared
with the older diagnostic. Compare the newly recomputed zero-transit case
against the new transit cases; do not subtract the old published RMSE from
a new score with different observations. `change_from_zero_transit` makes
that matched comparison explicit and retains worsening results as well as
improvements.

## Acceptance checks

The tests verify simultaneous flux integration, partial-window and
mixed-cadence support, exclusion of missing/estimated data, shared cohorts,
source composition, pulse-volume preservation in the transit module, and
unchanged predictions after future downstream targets are changed. Numerical
differences between scenarios are evidence about these declared assumptions,
not a closed water balance or demonstrated 14-day forecast skill.

## Post-primary component diagnosis

After inspecting the primary comparison, `--component-ablation` adds two
explicitly exploratory cases declared in `component_ablation.toml`: central
Feather/Bear transit with American transit held at zero, and central American
transit with Feather/Bear held at zero. They reuse the exact central delays;
no coefficient, geometry, speed multiplier or observation cohort is fitted.
The declaration identifies the original result and plan by hash.

The original four cases and their trajectories remain present. Since every
new source delay is already present in either the zero or central primary
case, adding these two compositions does not shrink their common support.
Tests verify unchanged original scores and arrays. The report marks this
stage `exploratory_component_ablation_after_phase1`; a favorable component
result is a hypothesis for independent testing, not confirmation or grounds
to choose a production case from this event.

This stage also adds a direct Keswick-to-Freeport `network_ledger`, using
Keswick plus the eight included tributary gauges against Freeport on one
common set of intervals. Internal mainstem stations do not enter it. This
is deliberately **not the sum of the five reach residuals**, whose valid
intervals differ. Missing terms and storage remain unresolved.

## Published April experiment results

The compute-server runs are preserved as byte-identical
[primary results](results/primary.json) and
[exploratory component results](results/components.json).
The [independent review](results/independent-review.json) records matched
comparisons, raw-quality exclusions, unresolved inputs and geometry vintages.
The [receipt](results/receipt.json) identifies both source queue jobs, bundle
and code fingerprints, original result hashes and retained trajectory hashes.
Large trajectories and input/code archives remain outside Git. The primary
JSON predates the component extension and has no `analysis_stage` field;
the receipt records its classification without rewriting the original bytes.

Central historical-proxy transit versus the matched zero-transit route gives
the following RMSE in m³/s:

| Target | Release pulse: zero → central | Later storm: zero → central |
| --- | ---: | ---: |
| Verona | 85.41 → 33.12 | 95.40 → 75.89 |
| Freeport | 69.39 → 117.84 | 98.34 → 91.12 |
| Tidally filtered Freeport | 47.58 → 101.10 | 86.04 → 80.20 |

The upstream improvement does not establish an improvement throughout the
river. Each isolated component also worsens the Freeport pulse, so the
regression cannot be attributed solely to American transit. All downstream
peak/recession timing remains censored by gaps. The original 54 trajectory
arrays and 168 native/daily score dictionaries are unchanged in the component
run. No scenario is adopted for production.

The direct whole-network ledger has inflow minus outflow of −20.97 million m³
over all 240 release-window hours (−3.43% of included inflow), and −63.13 million
m³ over 139 of 144 storm hours (−17.30%). These are unresolved storage, omitted
fluxes and measurement error, not measured diversions. Historical Gridley
sections date from 1987–1998; the fixed November geographic snapshot postdates
the event. These known-future-input hindcasts do not establish issued forecast
skill or validated 14-day travel times.
