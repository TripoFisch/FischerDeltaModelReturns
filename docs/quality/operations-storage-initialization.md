# Operations, continuous storage and consistent salinity initialization

December 4, 2026. These Bay compute experiments continue the
[previous drainage, river-budget and transport comparisons](physical-storage-and-transport.md).
They preserve the original cases and add declared comparisons. Revised observed
forcing and previously examined events make these diagnostic replays, not
evidence of operational 14-day forecast skill.

## Runoff: continuous accounting exposes excess delayed return

The [continuous runoff experiment](../../tools/validation/runoff_closure/README.md)
keeps groundwater and routing stores across January–February instead of treating
the two months as independent experiments. Soil assumptions and the generic
0.95 daily groundwater recession coefficient remain fixed. This is a test of
the existing return hypothesis, not a calibration against the new results.

| February comparison | Earlier static soil | Earlier independent return | Continuous return |
|---|---:|---:|---:|
| Flow RMSE, m³/s | 16.52 | 13.83 | 14.61 |
| Modeled volume, million m³ | 15.85 | 37.20 | 45.00 |
| Observed volume, million m³ | 29.52 | 29.52 | 29.52 |

Continuous return remains better than static soil on February RMSE, but loses
5.64% against the independent-return comparison and overpredicts volume by
52.4%. The carried February 1 groundwater store contains 10.229 million m³
more than the independently initialized store. About 7.796 million m³ of that
difference returns during February; 2.433 million m³ remains at March 1.
The earlier report explicitly used independent initialization, so this is not
evidence of a production reset defect. It shows why those separate experiments
cannot be described as a continuous water budget.

January is unchanged under first-origin initialization and remains worse than
static storage. The first November Stage IV window is unchanged; the later
window worsens sharply: continuous-return RMSE is 16.19 m³/s versus 3.37 for independent return
and 0.65 for static soil. November soil/rain histories also differ between
continuous and independent cases, so that regression cannot be attributed to
groundwater alone. The full zero-initial-groundwater alternatives and all
earlier comparisons remain reported. November persistence remains stronger.

![Daily flow and continuous groundwater storage](../../tools/validation/runoff_closure/continuous-storage.png)

All four modeled continuous budgets close within 4.55×10⁻¹³ mm, including
routing storage and the named unsupported-area sink. All 36 original arrays
remain pointwise identical. Daily gridMET is still spread uniformly over each
day in January/February; these tests do not validate hourly rainfall timing.
Conservative state carry is worth retaining. The assumption that all modeled
drainage returns through this generic slow reservoir is not ready for production.

## Reservoir and irrigation accounting: measured closure is still open

The [directed operations ledger](../../tools/validation/runoff_closure/ledger.py)
represents reservoir inflow/storage, releases, imports, irrigation withdrawals,
fish-farm branches and drainage returns. Internal transfers cancel when both
endpoints are enclosed. Unknown external transfers or endpoint storage prevent
a complete observed residual; they are never replaced with zero or fitted from
the outlet mismatch. All 18 event/control-volume budgets remain unresolved.

The [source audit](../../tools/validation/runoff_operations/closure_sources/README.md)
corrects an earlier meter-scope interpretation. The Resort fish farm draws from
the 36-inch main and returns water to the creek. An upstream total-main meter
therefore differs from net irrigation delivery after that branch. Counting the
main and Resort supply as separate lake exports would double-count water.
Caviar has a separate lake outlet. The downstream weir already includes the
generators and cone valve. These distinctions come from the district's
[2025 environmental report](https://ceqanet.lci.ca.gov/2025081052), PDF pages 16,
17 and 102, not reconstructed 2026 hydrographs.

The expanded ledger encloses a water-delivery network. Irrigated land lies
outside that accounting boundary even when it remains geographically within
the watershed; crop consumption, field storage and drainage return must not
be confused with an export from the whole catchment. Emergency lake-to-Kreth
pumping, main leakage and channel atmospheric exchange remain possible terms.

The public state water-use datastore contains district records through 2024
and no rows for the four examined rights with year 2025 or later. District
pages and board attachments did not provide the required event records. This
is a documented search limitation, not proof that operator or CalWATRS records
do not exist. Historical monthly means, fish-farm operating ranges and the
December 1/3 storage snapshots cannot initialize January, February or earlier
November budgets. A concrete [operator data request](../../tools/validation/runoff_operations/closure_sources/DATA_REQUEST.md)
is prepared and remains unsent.

The next runoff decision requires independently supported release/import/
withdrawal hydrographs, endpoint storage and upstream basin inflow. The dam
drains 17.94% of the catchment, but that area fraction is not a measured flow
fraction. Tuning groundwater to absorb these unknown operations would hide
the cause of the error.

## Sacramento: measure stage changes before adjusting routing

The [mainstem storage comparison](../../tools/validation/river_storage/README.md)
starts with the earlier six-gauge river ledger plus Colusa Drain, Ridge Cut and
Big Notch. It subtracts estimated main-channel storage change on exactly the
same covered intervals as the measured fluxes. It never subtracts a full-window
endpoint change from a flux integral with gaps.

The declared low/median/high width cases use pre-April measurements at Wilkins,
Verona and Freeport. Width and temporal stage change vary linearly along each
frozen reach, and their product is integrated exactly. These are sensitivity
assumptions, not surveyed floodplain volumes or statistical uncertainty bounds.
The November line geography postdates the April events. The old Gridley
1987–98 lower-Feather proxy is not used for these mainstem widths.

Wilkins and Verona publish NAVD88 stage; Freeport supplies local gauge height.
Only temporal differences enter the storage calculation, so incompatible
absolute datums are never interpolated together. The published NAVD88/local
offsets remain constant at Wilkins and Verona, but those copies share sensors:
agreement does not rule out a common undocumented shift. Freeport's current
absolute datum remains unresolved. All cases assume stable within-window
station references.

Tributary reaches, Colusa Drain, bank storage and connected floodplain volumes
remain outside this mainstem calculation. Missing Fremont crest flow is not
zero, and Big Notch's low-flow accuracy caveat remains. This test diagnoses
accounting; it cannot validate pollutant travel time or full spill curves.

The new stage requirements retain the earlier common support exactly. The
table reports signed unresolved mean flux in m³/s, before and after the median
width storage correction. A smaller absolute residual is better accounting
agreement, not a forecast improvement.

| Window | Covered hours | Wilkins–Verona, before → after | Verona–Freeport, before → after |
|---|---:|---:|---:|
| April pre-origin | 68.25 / 72 | −35.11 → −24.82 | −0.80 → +3.74 |
| April release pulse | 186 / 240 | +8.65 → −12.44 | +8.60 → −13.81 |
| April later storm | 123 / 144 | −56.12 → −63.97 | −20.29 → −24.64 |
| November | 303 / 336 | −78.16 → −71.30 | +2.72 → +4.81 |

Upper-reach accounting improves before the April pulse and in November,
but worsens during the pulse and later storm. The lower reach worsens in all
four windows. All three width cases give the same direction of change.
In November, estimated upper-channel storage releases 7.48 million m³,
against an initial upper residual of −85.26 million m³. This reduces the
absolute covered residual by 8.8% under the stated assumptions, without
identifying the cause of the remaining deficit. It does not resolve the
Freeport problem.

The archive includes concrete geometry-acquisition leads, including DWR's
March 2025 DEM 4.3 release and a partial 2011 USGS Verona–Knights Landing
survey. Release dates do not make all underlying surveys contemporary, and
neither was silently substituted into this fixed comparison. Current lateral
flows, withdrawals, ratings and connected storage remain higher-priority
constraints than fitting a travel-time coefficient to the residual.

## Salinity: use the same constituent through warmup and analysis

The [consistent initialization experiment](../../tools/validation/assimilation/consistent_initialization.md)
carries the previous fixed conservative-conductance proxy, κ, from the actual
August 4 QUAL start. Historical warmup uses archived HYDRO water, followed by
conservative transfer to the expanded grid and seven days of our own hydraulics
before each origin. This is not our own solver's water from August onward.
The original zero initial EC and all prescribed source-conversion rules remain
fixed; κ is a conductance proxy, not a directly measured mass of salt.

The gauge observation operator first interpolates κ and then maps it to EC.
Each modeled reading is converted before the pre-origin EC mean is formed.
The existing bounded log-excess-EC initialization keeps its base, observation
error ratio and spatial scales. Its correction is applied in EC coordinates
and mapped back to κ, with the actual added κ inventory counted separately.
This is a heuristic EC-coordinate analysis, not an optimal assimilation scheme
derived for κ-space errors. No direct ground increment is applied.

Both free and initialized branches use the same water, sources, dispersion,
geometry, observation masks and eight withheld stations as the earlier suite.
Full-warmup versus late-conversion free branches isolates the warmup change.
Comparing initialized branches also includes the resulting change in analysis
innovations. All four event windows have now been reused; the former October
18 reserved case is not a fresh holdout in this round.

Matched withheld station-day EC errors, with lower values better:

| Origin | Original initialized EC MAE, µS/cm | Earlier κ converted at origin | Consistent κ warmup + initialization | Absolute / relative error change versus earlier κ |
|---|---:|---:|---:|---|
| November 17 | 538.76 | 509.40 | 501.74 | −1.50% / +1.28% |
| October 3 | 626.95 | 638.85 | 642.19 | +0.52% / +3.75% |
| November 2 | 514.47 | 574.73 | 585.84 | +1.93% / +10.16% |
| October 18 | 581.55 | 559.98 | 557.82 | −0.39% / +11.83% |

Absolute error improves in two events and worsens in two against the previous
conservative-transport treatment. Relative error worsens in all four. Against
the original EC treatment, the storm improves 6.87% in absolute error and 1.86%
in relative error, but November 2 worsens 13.87% and 30.49%, respectively.
These are conditional diagnostic scores, not a claim of forecast superiority.
Without origin analysis, full κ warmup worsens both error measures in all four
events versus conversion at origin. Initialization offsets part of the error;
that does not establish that the warmed background represents the river better.

The station detail matters. In the storm, Port Chicago improves 6.6% against
original initialized EC while Middle River worsens 21.6% and Emmaton 45.6%.
October 3 again improves Port Chicago, but worsens Bacon Island, Middle River,
Emmaton and Antioch. The complete station and lead tables retain these harms.
Changing dispersion merely to recover the aggregate score would obscure this
regional pattern; source chemistry, boundary concentrations and circulation
need separate checks first.

All four cases pass the declared physical and parity gates. The original water,
EC origin states, verification observations and reference trajectories remain
unchanged. Historical transport, grid transfer, initialization additions and
forecast transport have separate inventory checks. The storm transfer residual
is about 2.32×10⁻¹⁶ of common inventory. This numerical consistency does not
validate the empirical chemistry relation. All 3,099 modeled ground cells
remain dry, so the historical cases cannot validate flood-salt exchange.

The full suite used 1,322 CPU seconds, about 22 minutes elapsed and 1.20 GB
peak memory, under one CPU, 8 GiB and an effective 40-minute startup timeout.
No parameters were retuned and all four declared cases completed.

![All four salinity events, with and without origin initialization](../../tools/validation/assimilation/consistent_initialization.png)

## What is retained, and what comes next

Retain the directed operations ledger, continuous state carry, common-support
stage-storage calculation and constituent-consistent analysis as tested research
components. Their conservation and provenance checks are useful even where the
scores worsen. The generic all-return runoff assumption, approximate reach
widths and empirical chemistry relation remain hypotheses requiring independent
constraints. These results do not justify enabling new live runoff or salinity
settings.

The next priorities are measured Lake Amador imports/releases/storage and
irrigation returns; current Sacramento lateral flows and connected storage;
and salinity source chemistry and regional boundary/transport attribution.
Those data separate omitted water or salt from a parameter error. Preserve
the permanent matched forecast contest while doing this work: conditional
historical improvements do not answer whether we beat competitors at 14 days.

Fifty focused tests pass across runoff/storage/bypass accounting and native
salinity fixtures. Independent salinity reconstruction checks 49,056 scalar
metric values over 446 matched withheld station-days; these are not 49,056
independent observations. All 28 preserved reference arrays match exactly.
Independent runoff reconstruction and random-quadrature storage checks provide
separate numerical audits. Raw source bundles, frozen plans, results and resource
receipts are retained on the compute server; the production hypotheses remain
disabled.
