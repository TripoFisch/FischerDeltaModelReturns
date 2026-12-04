# Soil drainage, Sacramento operations and salinity transport

Follow-up: [continuous budgets, Sacramento storage and consistent initialization](operations-storage-initialization.md)
extends these experiments and preserves their original outcomes. In particular,
the independent monthly runoff cases below do not describe a continuous
two-month groundwater replay.

December 4, 2026. This round continues the [previous quality experiments](quality-followup-20261204.md)
on the Bay compute server. It separates three questions: whether an equation
conserves the quantity it claims to carry, whether its assumptions represent
this particular river, and whether it improves prediction on independent events.
Passing the first question does not answer the other two. A poor score also does
not justify discarding a verified conservation or state repair.

## Soil coverage and drainage

The [soil audit and continuous-drainage experiment](../../tools/validation/runoff_drainage/README.md)
retains a tested research kernel that drains soil above field capacity and
accounts for delayed return through a finite reservoir. Water below field
capacity is removed by ET alone. No event reset creates water, and surface
overflow, drainage, ET and changes in storage close the stated budget.
This is a linear drainable-zone approximation, not a resolved soil profile or
proof that the assumed recharge returns to the creek.

The earlier unsupported 21.46% of catchment area is now classified. About
14.36% of the whole catchment is mapped rock, 1.46% water and 1.23% mined land;
the rest includes unnamed components and soils without usable profiles.
Rock is not automatically impermeable. Its fracture storage, infiltration and
connection to the river remain unmeasured. Unsupported-area zero/CN/all-rain
cases remain explicit sensitivity bounds rather than invented soil properties.

| Comparison | Previous static storage | Declared drainage + slow return | Interpretation |
|---|---:|---:|---|
| February flow RMSE, m³/s | 16.52 | 13.83 | 16.3% improvement in the additional month |
| February peak timing | 25 h early | 7 h early | Clear improvement with complete observations |
| February flow MAE, m³/s | 7.17 | 7.40 | Slightly worse |
| February covered volume, million m³ | 15.85 | 37.20 | Observed 29.52; return case is 26% too high |
| January flow RMSE, m³/s | 10.87 | 13.12 | Worse on the previous comparison |
| January covered volume, million m³ | 14.88 | 49.83 | Observed 23.06; return case more than doubles it |

November return cases also regress and lose to persistence. All 36 structural
sensitivities remain reported, without selecting the best after seeing scores.
Drainage exported from the modeled catchment has smaller, mixed effects.
February's plan was frozen before acquiring its observations; January and
February use separate declared initial groundwater stores, not a closed
two-month groundwater replay. The forcing is observed/revised weather, so
these comparisons diagnose hydrology rather than establish forecast lead skill.
January/February rainfall is daily gridMET spread uniformly over each day;
the February timing gain is conditional on that reconstruction and does not
validate subdaily rainfall timing.

![January and February flows and matched cumulative volumes](../../tools/validation/runoff_drainage/drainage-comparison.png)

The [Dry Creek operations audit](../../tools/validation/runoff_operations/README.md)
shows why outlet recession alone cannot identify groundwater. Lake Amador
regulates roughly 17.94% of the catchment; its documented capacity is 27.14
million m³, with irrigation exports and Pardee imports. Reconstructed historical
monthly storage varies on a scale comparable to the model's January volume deficit,
but this is not an event-specific explanation. We have not obtained the 2026
release/import/diversion and storage series. The historical means and a
December 1 storage point cannot be substituted for earlier boundaries.
The documented weir already includes generator and cone-valve flow; those
records must not be added twice. Downstream creek irrigation withdrawals,
returns and channel storage/exchange are additional gauge-budget terms.

Retain the conservative solver now. The next operational gate is to constrain
the unregulated subcatchment and measured releases separately, and identify
which drainage returns, remains in storage, or leaves the basin. Do not tune
groundwater to compensate for unknown reservoir operation.

## Sacramento operations and storage

The [signed bypass comparison](../../tools/validation/river_operations/BYPASS.md)
adds measured Colusa Basin Drain inflow, Ridge
Cut Slough exchange and Big Notch outflow. Colusa minus Ridge Cut expands the
control volume; it is **not measured Knights Landing gate flow**. Additional
drain laterals, withdrawals and changes in storage remain unknown.

The table reports measured inflow minus outflow in m³/s on the common valid
intervals for every available case. A negative number is a water-budget
deficit, not a measured storage change or forecast error.

| Window | Common hours | Original Wilkins–Verona residual | Expanded Colusa volume + Big Notch | Verona–Freeport residual on same hours |
|---|---:|---:|---:|---:|
| April pre-origin | 68.25/72 | −41.37 | −35.11 | −0.80 |
| April release pulse | 186/240 | +5.14 | +8.65 | +8.60 |
| April later storm | 123/144 | −59.65 | −56.12 | −20.29 |
| November transfer | 303/336 | −94.37 | −78.16 | +2.72 |

The added boundaries reduce the absolute November upstream mean residual by
17.2% on this support, leaving a large unresolved balance. The pulse balance worsens. Its
186-hour original residual must not be compared with the earlier 217-hour
result of −8.53 m³/s: newly required sources change the coverage and even its
sign. Every before/after comparison here uses the same intervals. Verona's
internal boundary cancels in the exterior ledger.

Big Notch contributes about 1.06 m³/s of mean outflow in the matched April
storm; the provider warns of increasing uncertainty below 500 cfs. Fremont
crest flow records are invalid/missing, not zero. Gate percentages cannot
supply a discharge without heads and a defensible rating. Sutter and Natomas
flow coverage remains unresolved. A DWR operating-history account rules out
a major Sacramento Weir gate opening in the April period, but does not supply
a continuous leakage/flow boundary or cover the entire later November window.

The CDEC clock is checked against the same Wilkins gauge: PST year-round
alignment fits both windows best. April shows an unresolved 179 cfs difference
between records, consistent with a rating/source-vintage difference but not
a provider-confirmed rating revision. Clock alignment does not erase that
measurement uncertainty. No modern channel/storage geometry was substituted.
Earlier travel-time tests use the 1987–98 Gridley sections as a lower-Feather
upstream proxy, pre-April mainstem measurements and November line geography.
They must distinguish wave speed from material travel.

Retain the observed signed boundaries and missing-data rules even where the
residual worsens. Next, constrain Colusa Drain storage and lateral exchange,
Sutter/Natomas inflows, withdrawals and modern reach storage before adjusting
Sacramento travel times. These accounting gains are not evidence of improved
spill passage or 14-day river forecasts.

## Salinity transport

The [constituent and flux experiment](../../tools/validation/assimilation/transport_followup.md)
tests an actual mixing problem: the current solver conserves EC times volume,
but electrical conductivity is nonlinear under mixing. A published San
Francisco Estuary chemistry relationship supplies a limiting-equivalent-
conductance proxy, κ, which can be transported conservatively and converted
back to EC for comparison with the unchanged observations. κ-volume is not
kilograms of dissolved salt, and its empirical chemistry relation is not
universal.

The experiment transforms each source separately, not an already averaged
EC load. All channels, pools, ground and origin states are accounted for.
A declared continuous low-EC extension preserves the dilute limit; it is an
explicit numerical approximation, not a fitted or published chemical law.
The inverse uses the same monotone function. Existing water, geometry,
dispersion and initialization parameters remain fixed.

| Fourteen-day event | Original initialized EC MAE, µS/cm | Initialized κ case MAE, µS/cm | Change |
|---|---:|---:|---|
| November 17 storm | 538.76 | 509.40 | 5.45% better |
| October 3 transfer | 626.95 | 638.85 | 1.90% worse |
| November 2 transfer | 514.47 | 574.73 | 11.71% worse |
| Reserved October 18 | 581.55 | 559.98 | 3.71% better |

The table uses the fixed matched station-day absolute
error aggregation; the detailed report also retains relative, station and
lead scores. Relative error improves only in the storm. Even the reserved
event's absolute improvement accompanies a 4.59% relative-error regression.
Storm improvement does not imply every station improves.
Port Chicago's initialized daily MAE improves 4.6–5.8% in every window, while
Emmaton worsens 21.6–38.6% and Middle River 3.7–8.6% in every window. November 2
worsens at seven of eight withheld stations. The geographically consistent
tradeoff matters more than selecting a favorable overall average.

All four windows pass the declared conversion and independent carried-quantity
budget checks; both original branches reproduce the frozen earlier trajectories
exactly in each of the three reused windows. The independent water ledger
is reported separately: the storm has a net residual of −9,139 m³, about
5.27 parts per million of its initial volume, with a largest individual-step
residual of 6,982 m³. This is small in bulk but not exact water closure.
The wet-ground fixture checks accounting; dry historical ground does not
validate real flood-salt exchange. The suite used 808 CPU seconds and about
1.20 GB peak memory in the single bounded research slot.
Across all 16 branches the largest independent carried-quantity residual is
1.71×10⁻⁹ of throughput; origin roundtrip error is at most 1.87×10⁻⁹ µS/cm.

Seven days of legacy EC warmup produce the origin states before conversion.
This isolates post-origin transport and is not a fully consistent κ warmup
or κ-space assimilation. The boundaries mix measured, estimated and reference
histories; old geometry and dispersion remain. The first three events were
previously scored. The fourth was reserved in these recent phases but overlaps
older exploratory data, so even it is not an untouched forecast holdout.

Retain the tested conversion and independently integrated flux audit as
research components. The next comparison needs consistent warmup and source
chemistry checks before separating dispersion, vertical mixing and boundary
errors. An EC-calibrated dispersion coefficient can compensate for nonlinear
mixing, so a more defensible carried constituent need not improve that existing
calibration immediately. Changing dispersion now to recover these particular
scores would obscure the diagnosis.

## Incorporation and the next experiments

The tested physical components are retained in the research code. Their
uncertain regional assumptions remain explicit, with both gains and failures
preserved as acceptance cases. The live runoff/assimilation switches are not
enabled by these research results. The compute experiments use one bounded
slot, leaving weather collection capacity reserved.

Thirty focused regression tests pass across the previous storage cases, new
drainage and bypass accounting, and four native transport tests. Independent
soil integration and score recomputation supplement the implementation tests.
Plans, input sources, executed code, all outcomes and compute-resource receipts
are retained. The regular compute worker is restored, the pinned compute
checkout remains clean, and both GEFS collection and transfer last completed
successfully. Their timers were verified active after the research jobs.

The permanent matched contest remains the route to answering whether we beat
raw source models and strong simple forecasts at each lead. The previous
snapshot had less than one day of prospective support. This round's revised
weather and solver replays do not establish an operational 14-day forecast.
