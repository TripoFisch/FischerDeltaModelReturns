# What can a smaller grid carry through a tide?

Four moving layers reproduced **12-hour salt changes in the east** much more closely than a single depth mean. The gain survived both an identical time step and removing the volumes touching the original shoreline. The deeper representation slightly worsened the San Pablo corridor as a whole. Shallow San Pablo temperatures remained too warm in every vertical treatment.

**The reference here is a forecast.** We reconstructed the evolving salt and temperature fields in NOAA’s San Francisco Bay Operational Forecast System (SFBOFS) using its original currents and water levels. This tests where simplification loses information. It gives no measure of accuracy against independent instruments. Sturgeon and NOAA cannot be ranked from this experiment.

## What was compared

Start at 07:00 UTC on 31 December 2026. Run to 19:00 without resetting the tracers. The three additional runs each last four hours and start with their own initial field at 07:00, 11:00 and 15:00. All hydrographic inputs come from the 03:00 forecast attached to the 04:45 issue available by 06:37:35. No new forecasts or observed targets were used. The [source receipt](../gate_resolved_faces_20261231/receipt_grid.json) records its identity. The [earlier section and volume study](../bay_resolved_corridors_20261231/README.md) explains the channel and shoal locations.

The values below are root mean square differences, weighted by the volume of water present at the end. Smaller differences mean a closer match to the original fields. Holding the initial field in each volume is the comparison. The moving columns use the same 2,108 steps, signed net transfers and the concentration on the upstream side. All are scored as depth means.

| Twelve-hour salt difference, practical salinity units | Hold | One group | Two groups | Four groups |
| --- | ---: | ---: | ---: | ---: |
| All 6,916 supported volumes | 0.427 | 0.351 | 0.213 | 0.178 |
| Interior only | 0.412 | 0.337 | 0.203 | 0.171 |
| Suisun and Carquinez interior | 2.130 | 2.096 | 0.985 | 0.567 |
| Eastern survey corridor | 1.145 | 0.686 | 0.431 | 0.296 |
| San Pablo survey corridor | 0.182 | 0.078 | 0.081 | 0.081 |
| San Pablo sub-bay | 0.333 | 0.244 | 0.266 | 0.286 |
| Central Bay | 0.170 | 0.208 | 0.206 | 0.209 |

The [same-clock comparison](common.json) also gives 4-hour results. In time order, the whole-footprint salt differences went from 0.290, 0.141 and 0.248 with one group to 0.179, 0.088 and 0.130 with four. The eastern corridor lost ground in the middle run, from 0.292 to 0.327. The San Pablo corridor lost ground in all three. A tide in one issue cannot establish how these methods perform through different seasons or events.

| Twelve-hour temperature difference, °C | Hold | One group | Two groups | Four groups |
| --- | ---: | ---: | ---: | ---: |
| All supported volumes | 0.160 | 0.125 | 0.131 | 0.134 |
| Interior only | 0.160 | 0.124 | 0.130 | 0.133 |
| Eastern survey corridor | 0.159 | 0.106 | 0.094 | 0.089 |
| San Pablo survey corridor | 0.302 | 0.200 | 0.203 | 0.203 |
| San Pablo depths of 10 m or more | 0.307 | 0.122 | 0.123 | 0.124 |
| San Pablo depths of 1.6 m or less | 0.274 | 0.436 | 0.429 | 0.425 |

**What failed.** With area weights across the same footprint, holding temperature won at 0.179°C. One, two and four moving groups missed by 0.191, 0.198 and 0.200°C. With water-volume weights, holding also beat every matched moving treatment for South Bay temperature, temperatures along all banks and along the San Pablo corridor banks, both shallow corridor temperatures and Central Bay salinity. In the 11:00–15:00 restart holding won for San Pablo corridor bank temperature. No other 4-hour volume-weighted mask favored holding over every moving treatment. The 23 overlapping masks are diagnostics and cannot count as independent tests.

Across the 31 shallow San Pablo volumes, the four-group prediction was 0.418°C warmer on average than the source. That common difference accounts for 97% of its squared discrepancy. The deep core had a 0.039°C shift and only 10% of its squared difference was due to the mean. The eastern shallow corridor also had a warm shift, 0.172°C, responsible for 90% of its squared discrepancy. These figures are retrospective diagnostics. No offset was subtracted during a run. Heat exchange, boundary inputs and water retention remain possible causes.

## What moved and what remains unexplained

The [pressure volumes](march_inputs.json) assign all 54,120 original pressure nodes to 8,170 retained owners along connected water paths. Their water is the original median dual area times the contemporaneous total depth, summed over assigned nodes. The same owner assignment moves the initial property amounts. We aggregate 125,680 original median faces between owners into 20,793 links. The signed total on each owner matches its original median transfer within 0.000001 m³/s. The 6,916 volumes with complete geometric support cover 1,869.7 km². Removing the volumes touching the original boundary leaves 4,328. This is a forecast-grid comparison. The pressure volumes provide no new surveyed bank geometry.

Current snapshots and water depths define rates at hourly instants and their half-hour midpoints. We linearly interpolate each directional rate between these samples. The greatest difference from hourly Simpson integration was 5.293 m³/s in a time-mean link rate. Each step brings in at most 65% of the ending water. Contact rates are antisymmetric. A depth partition groups the 20 original equal sigma layers in order. For the coupled method, the outward horizontal rate of each group plus its net vertical outflow must equal its thickness fraction times the entire column’s outward rate. Cumulative imbalances from the surface determine the internal rates. None passes through the surface or bed. This transports the donor concentration vertically. It omits mixing from turbulence.

A remaining mismatch in a step equals ending minus starting volume plus outgoing minus incoming transfers. We assign it the local concentration at the start of that step and record the resulting change of scalar amount. The temperature ledger is volume times temperature. Heat capacity, density and surface heat forcing are absent. The maximum relative error in the signed scalar ledger must stay below 5 parts in a trillion after including this adjustment. That numerical check cannot establish a closed physical system.

| Sum of absolute unmatched water over 12 hours | Share of starting volume |
| --- | ---: |
| All geometrically supported water | 4.29% |
| Interior volumes | 3.40% |
| Volumes on the boundary | 86.23% |
| San Pablo survey corridor | 8.04% |
| Shallow San Pablo corridor | 41.66% |
| Deep San Pablo corridor core | 4.47% |
| Eastern corridor | 7.88% |
| Suisun and Carquinez interior | 7.81% |

These sums include repeated movement of water. They measure the burden of the closure assumption, without claiming a fraction of unique water lost. Summing only after 30-minute cancellation gives 4.19% across supported volumes. Across all 8,170 owners, including incompletely represented external water, the gross substep total was 27.13 billion m³, compared with 0.287 billion m³ net added. The one-, two- and four-group prescriptions have the same column adjustment on the common clock. We could not infer the true composition of entering water.

## Other tests and failures

* **Opposing currents.** In the [one-group experiment](transport_check.json), holding all starting concentrations gave a 12-hour salt difference of 0.427. Net donor transfer gave 0.351. Retaining opposing donor currents separately gave 0.341. The retained opposing currents increased temperature discrepancy from 0.125 to 0.140°C.
* **Reducing numerical spreading.** A centred correction exchanges additional equal and opposite amounts. Both capacities limit it to each interacting volume’s local concentration range. With net transfer this cut San Pablo salt discrepancy from 0.078 to 0.039. The same change raised the whole-footprint discrepancy from 0.351 to 0.553. With separate opposing rates the result was 0.550. Bounding the result did not protect it from being wrong.
* **Storage interpolation.** A manufactured ramp failed our original assumption that cancelling water adjustments always cancel scalar amounts. Concentration changes between the two adjustments. The total rose from 3 to 3.0013081395 as the ledger predicted. A quadratic volume path removed both adjustments in that example. Its unrestricted form could overshoot supplied volumes. The [restricted curve](balanced.json) limited 15,419 of 196,080 owner intervals. Whole-footprint one-group net salt difference changed only from 0.35087 to 0.35074. With [twice as many steps](refined.json) it was 0.35032, or [0.35019 with both changes](refined_balanced.json).
* **Leaving depth groups disconnected.** Over 12 hours and all owners, omitting vertical exchange increased the sum of absolute half-hour water adjustments from 27.08 to 52.25 billion m³ for [two groups](layers_2.json) and 54.27 billion m³ for [four](layers_4.json). Their improved depth-mean temperature differences therefore depend on a different unresolved-water assumption. The four-group net transport without vertical exchange gave a salt difference of 0.694 when scored against matching layers. With vertical exchange it was 0.244, compared with 0.455 when holding. The corresponding coupled temperature differences were 0.160°C against 0.165°C held. The bounded centred correction worsened those coupled discrepancies to 0.489 and 0.181°C.
* **Reproduction guard.** The first same-clock export hashed a depth-mean target alongside a layered initial field. Its interval identity test failed correctly. The corrected export hashes the profile and the mean separately. The scores and water budgets were unchanged.

## Decision

Keep four-group donor transport as a candidate for the eastern reaches. Keep the simpler depth mean as the San Pablo control. Check actual eastern boundary composition and the heat and water budgets of shallow cells before carrying either method into a forecast. No change to the live solver, forecast or scorecard.

[Original plan](PLAN.md) · [Vertical and storage tests](LAYERS.md) · [Clock controls](CLOCK.md) · [Reproduction](REPRODUCE.md) · [Lab record](../../../docs/lab-notebook/entries/bay-pressure-march-20261231.json)
