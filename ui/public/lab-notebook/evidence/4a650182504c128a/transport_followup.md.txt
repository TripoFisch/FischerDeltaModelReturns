# Conductance mixing and the transport budget

This is a research comparison of the transported constituent, with no production
change. It retains the original own-water hydraulics, geometry, dispersion,
boundary data and pre-origin analysis. The fixed plan is
[`transport_followup_plan.json`](transport_followup_plan.json).

The physical representation changes materially, but forecast skill is mixed.
For the once-initialized branches, matched daily-mean EC errors across the
eight fixed withheld stations are:

| 2026 window | EC absolute MAE | κ absolute MAE | EC relative MAE | κ relative MAE |
| --- | ---: | ---: | ---: | ---: |
| Nov17–Dec1 storm | 538.76 | 509.40 | 12.85% | 12.45% |
| Oct3–Oct17 | 626.95 | 638.85 | 15.23% | 16.95% |
| Nov2–Nov16 | 514.47 | 574.73 | 13.74% | 16.27% |
| Reserved Oct18–Nov1 | 581.55 | 559.98 | 10.94% | 11.44% |

Absolute MAE is in µS/cm. Both measures average matched station-day errors;
these are not quarter-hour MAEs. The storm has 110 eligible station-days because
two Bacon Island days lack sufficient observations; the other windows have 112.
Within each window all branches use the same masks and no station replacement.
The [complete results](transport_followup_results.json) retain both free and
initialized branches, station/day scores, quarter-hour metrics, coverage and
inventories. The [receipt](transport_followup_receipt.json) records hashes,
source materialization, declared gates, tests and runtime.

Port Chicago's initialized daily MAE improves 4.6–5.8% in all four windows.
Emmaton worsens 21.6–38.6% and Middle River worsens 3.7–8.6% in all four.
November 2 worsens at seven of eight stations. The reserved window improves
absolute aggregate error 3.71% while worsening relative error 4.59%, with five
stations worse. A western high-EC improvement does not establish an interior
Delta improvement. The free branches' relative aggregate errors worsen in all
four windows. No production promotion is supported by these results.

![All station changes, including failures](transport_followup.png)

Each bar is κ versus EC transport with the same origin-state treatment;
negative values improve daily absolute MAE. The reserve is shown alongside all
reused windows, not selected as a favorable example.

The current engine conserves electrical conductivity (EC) times water volume.
EC is not a conservative mixing variable. Hutton and Roy's
[2023 San Francisco Estuary study](https://escholarship.org/content/qt2q52q4d5/qt2q52q4d5.pdf)
examines this limitation for DSM2 and proposes limiting equivalent conductance,
κ, as an alternative. Their regional empirical relationship is more consistent
across major source waters than treating practical salinity as a universal
conversion of river and agricultural-drain EC. The same study warns that
dispersion calibrated with EC can compensate for its nonconservative behavior.
Changing the constituent therefore need not improve every existing calibration.

The fixed conversion uses that paper's Eq.7, including its seawater endpoints
52,300 EC and 75,636 κ, above 250 µS/cm. Rounded published coefficients leave a
small jump at the paper's separate low-EC approximation. A declared quadratic
bridge below 250 joins the polynomial while preserving κ/EC→1 at dilution; it
differs from κ=EC by at most 11.4469 µS/cm. The inverse solves this same monotone
relation, avoiding the paper's separately fitted inverse. Values outside the
finite declared domain fail without clipping. These are conductance proxies;
κ×volume is **not kilograms of dissolved salt**.

An equal-volume mix of 100 and 25,000 µS/cm gives 12,550 if EC is averaged, versus
13,258.1 after averaging κ and converting back. No model observations or fitted
parameters enter this mixing example. The nonlinear difference is material,
but the empirical chemistry conversion remains uncertain.

## What the experiment holds fixed

Seven days of original EC transport produce two saved origin states: free and
the existing once-initialized analysis. Four branches then run 14 days:
`ec_free`, `ec_once`, `kappa_free`, and `kappa_once`. The κ branches convert every
cell, node, pool and ground concentration and each prescribed inflow/drain and
tidal boundary separately. Analysis observations and parameters remain those of
the original experiment. Measured verification EC is never transformed.

All origin cell/pool/node values roundtrip within the declared 1e-6 µS/cm limit.
At a gauge between cell centers, interpolation occurs in the carried quantity
and is then converted to EC. Nonlinear interpolation therefore also differs
between the constituent representations; the cell-state equality does not
assert exact equality of every interpolated origin gauge value.

This isolates **post-origin transport**. It is not a fully consistent κ warmup
or κ-space assimilation. The Nov17, Oct3 and Nov2 windows were already scored
in earlier phases. Oct18–Nov1 was reserved in the recent phases, but overlaps
legacy exploratory data and is not absolutely untouched validation. The plan
runs it after numerical/physical gates, regardless of score direction. No
parameter, gain or component is selected after seeing these outcomes.

## Independent numerical accounting

The research ledger explicitly sums channel-cell, pool and ground inventories;
junctions store no water. It independently integrates prescribed loads and
tidal inflows, plus outgoing node/pool concentrations at every actual transport
substep. The existing variance hook exposes those numerical face states
without changing them. Only after this calculation are engine counters used
for comparison. This tests numerical accounting, not whether the modeled
exchange matches the real estuary.

Water volume and net boundary/external flow have a separate ledger. Each branch
also tallies the alternate quantity: κ-volume in the EC branch, and EC-volume
in the κ branch. Their residuals measure nonlinear mixing in that alternate
representation and must not be presented as numerical mass leaks.
Internal solver closure also does not validate the Sacramento-to-Delta water
budget against river observations; that is a separate experiment.

The original branches exactly reproduce 346,752 prior quarter-hour values.
Maximum cell/pool/node conversion roundtrip error is 1.87e-9 µS/cm. The largest
independent carried-inventory residual is 1.71e-9 of incoming-plus-outgoing
throughput across the 16 branches. Those numerical gates all pass. In the storm,
EC transport nevertheless loses 7.46e11 and 7.69e11 κ-volume relative to the
explicitly transformed inflow/outflow ledger for free and once-initialized
states. The κ branches conserve κ; their EC-volume residual is expected from
nonlinear mixing. This distinction is the informative physical result.

The storm water ledger has a net residual of −9,139 m³ against 1.735 billion m³
initial water, about 5.27 parts per million; the largest individual-step residual
is 6,982 m³. The maximum internal junction imbalance is 0.00219 m³/s. Residuals for
Oct3, Nov2 and Oct18 are −32,523, −1,084 and −1,067 m³. These are retained rather
than described as exact water closure. All 3,099 ground cells remain dry in
every replay; this study cannot validate actual flooded-cell salt transport.

The suite ran on Bay compute at one CPU, with an 8 GiB cap and no network access:
808.15 CPU seconds, peak 1.20 GB, successful exit. Four native regression tests
passed before the first replay. The research slot was released afterward.

The auditor is scoped to `qual_driver`'s split, nonnegative external inflow and
outflow fields. It does not support arbitrary signed-inflow `Water` objects
from other callers. The mathematical conversion and state/source conversion
helpers are reusable research opt-ins; nothing changes a live constituent.

The next scientifically defensible comparison is a consistent constituent
spinup and observation operator, with the same chemistry fixed beforehand.
Before a default change, check the conversion against paired ionic or chloride
samples across river and drainage sources and seasons. Dispersion, boundary
gradients and vertical structure need independent constraints, rather than
adjustments chosen to remove the station errors exposed here. A future dynamic
land-salt store would also have to carry the same conservative quantity.

## Reproduce

Use the existing frozen closure and proven Linux/native runtime. Run the four
native tests before the suite, keeping the same resource limits and mixed
historical-boundary classification:

```sh
python -m pytest python/tests/test_transport_followup.py -q -p no:cacheprovider
python tools/validation/assimilation/transport_followup_suite.py \
  tools/validation/assimilation/transport_followup_plan.json \
  /srv/fdmr-compute/salinity/frozen-20261204 \
  /srv/fdmr-compute/salinity/diagnosis-20261204 OUTPUT_DIRECTORY
python tools/validation/assimilation/transport_followup_summary.py \
  --directory OUTPUT_DIRECTORY \
  --results tools/validation/assimilation/transport_followup_results.json \
  --figure tools/validation/assimilation/transport_followup.png
```

The plot alone can be regenerated from the committed compact results using the
last command with `--directory` omitted. No uncommitted trace arrays are needed
for plotting. Raw arrays are retained on compute and their hashes are recorded.
The exact executed suite coordinator is preserved in
`transport_followup_suite.executed.txt`; the `.py` version changes only import
ordering and the equivalent `UTC` alias for lint compliance. The executed core
experiment and plan bytes are unchanged.

The four tests cover the monotone/continuous conversion and inverse, the dilute
limit and rejected extremes, a nonlinear mixing counterexample, pointwise
equality of audited and unmodified transport, and independent budgets with a
growing reservoir and genuinely wet ground. Test fixtures validate accounting;
dry historical ground cannot validate real flood-salt exchange.
