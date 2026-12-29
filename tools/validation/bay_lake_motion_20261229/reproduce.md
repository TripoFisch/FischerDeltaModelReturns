# Following the water draining back from tidal margins

These experiments change where salt travels when the tide rises and falls. They use existing Sturgeon water histories and the station records from the [six previous tests](../bay_island_return_20261229/reproduce.md). The research source is 11ecb000cd886c7cc8649b5db1c8aeabf468ec70. The six simulations reconstruct conditions in 2026. Some forcing was only available later, so these tests cannot establish issued forecast skill.

## How much water can take a detour?

The [previous experiment](../bay_lake_exchange_20261229/reproduce.md) kept a fixed amount of side water and let equal volumes cross both ways. Here the margin fills as the local water volume increases. It drains only as the water recedes. The experiment uses the change in modeled volume. No observed water level, inferred gate cycle or target conductivity determines that motion.

| Site | Water held on the side | Important uncertainty |
|---|---|---|
| [Doughty Cut](cut-plan.md) | In channel 205, water above the lowest stored volume of the 25 hours before launch, down to zero when the water recedes farther | [Field and operator notes](../bay_grant_followup_20261229/operations.md) identify side storage. Its actual bed height, flap operation and the sensor's position in the moving water remain uncertain. The eastern and western Grant Line conductivity sites stay on channels 206 and 213. |
| [Sherman Lake](sherman-plan.md) | In reach 297, the share outside a 1,560 m central ribbon within an apparent 1,900 m width | The [satellite water threshold](../bay_sherman_followup_20261229/README.md) does not measure depth, velocity or lateral currents. |
| [Discovery Bay](lagoon-plan.md) | The farther part of the western residential complex, with 1.255 × (1 − 0.3722) / 2.387 of the original pool volume. Keep the opening at 197. | [Visible surface and water paths](../bay_montezuma_20261229/discovery-route.md) give an area fraction. The volume fraction can differ. No new connection, pump or separate Willow Lake reservoir is assumed. |
| [Simultaneous](joint-plan.md) | All three locations at once, each using the same return rule | A near-additive response in mean station concentration would say little about hydraulic coupling, since flows are fixed here. |

## Where the returned water comes from

Begin with the original water and conductivity in each cell. Divide both water and dissolved tracer between mobile water and side storage at that same local concentration. All longitudinal transport stays in the mobile water. Each step lasts 300 seconds. Let H denote the total modeled volume at step end and S the side volume at step start. The mobile water after advection and dispersion holds H − S. This preserves the original net water flux during the step.

When the side volume grows, move the increase from the mobile water at its current concentration. When it shrinks, add the released water and its salt to the mobile water. At steady volume nothing crosses. This exchange takes place before sampling. The original discharge, initial total salt, gate and source histories are the same in all twelve variants. The transport callback makes no gauge correction. The order of longitudinal and lateral transport within the step is an approximation, and the native solver can use different internal step counts at smaller mobile volumes.

- **Mixed** returns a proportional sample of the whole side inventory.
- **Recent** returns the newest parcel first, a limit for a blind arm where the last water entering sits closest to the opening.
- **Oldest** returns the earliest parcel first, a limit for a loop that moves water around the margin.

The parcel methods split parcels to match each water movement. The mixed method carries the first moment of entry time. Water present at launch has unknown age. The reported duration is a volume-weighted mean for water that both entered and returned during the run. Water still on the side at the end is excluded. Slow passages are consequently underrepresented. The duration measures one visit to the side compartment, even if water exits and reenters several times. It cannot measure overall flushing time.

The [standalone tests](bench.py) apply a known sequence of additions and withdrawals and compare each return time and tracer amount with the analytical answer. A second test with four distinct, steady concentrations checks repeated filling and emptying. Each network run records initial and final side inventory, exchange, maximum volume discrepancy and tracer closure including side storage. Transfer discrepancies are in volume times conductivity. Network residuals divide the absolute scalar imbalance by the initial inventory.

## What the numbers mean

The six starts are August 19, September 3, October 3, October 18, November 2 and November 19. The first five last 336 hours and the last 332. Eight of 43 candidate sites were withheld from initialization. There are no new reserved dates here. The gauge score is root mean squared error in µS/cm, with at least 24 matched readings for each station, start and lead window. The arithmetic mean weights each eligible station and start equally. It is sensitive to stations with high absolute conductivity. Neighboring stations and consecutive readings can be correlated. The seven windows overlap.

- [Station records](exchange-records.json) include earlier and trial errors, mean signed bias in the original run, change in mean modeled concentration, matched sample count and error from persisting the last reading where available.
- [Regional scores](exchange-summary.json) include the eight-site subgroup, all losses over 5% and exactly paired comparisons using the [previous review procedure](../bay_drain_history_20261229/review.py). The reference in aligned rows is DSM2 QUAL, including the field named `hold`. The last-reading reference is used elsewhere. QUAL has much narrower coverage. A missing comparison has no winner.
- [Water movements and comparisons](response.json) include the earlier Doughty Cut result, mean changes at each start, matched persistence comparisons and modeled Discovery Bay concentrations. The exposed concentration represents the active pool. The whole-pool concentration includes the side inventory at each sample. Neither measures performance at a sensor deep inside the western arm. The interaction check compares the combined change in mean concentration with the sum of the three separate changes at each station and start. Errors themselves do not add this way.

A [follow-up diagnostic](components-plan.md) was registered after the transport calculations started and before inspection of matched errors. It asks whether a missed average or a missed variation drives the response. In the [component table](components.json), mean and variable give the root mean square of each period’s bias and the root mean within-period variance of the error. Their squares sum to the square of total. That total weights squared errors equally across station periods before taking the square root. It can differ from the original mean of station RMS errors. Delta_square is the trial mean square minus the original mean square. This diagnostic cannot change the advancement decision or correct a prediction.

A further [South Delta test](south-plan.md) followed the initial comparisons. The broad shoal gave higher regional errors with all three choices. Leave it unchanged in this test. Apply two disjoint partitions to the same water history, one in channel 205 and one at the western arm. The different rules mix the bank and return the most recent water from the blind arm. Uniform mixes both. Turnover releases the oldest water from both. The [paired records](south-records.json) reuse the unchanged control and retain the actual combined concentration results, including both side inventories. The [comparison](south-summary.json) and [paired persistence checks](south-checks.json) use identical masks. This is an exploratory follow-up on the same data. Its choice of locations reflects the earlier results.

## Repeating the checks

Use a writable scratch copy with the same relative folder layout or set VAL to the absolute tools/validation directory. Use Python 3.11 or later with assertions enabled and NumPy for the standalone tests. The following commands test the exchange rules, rebuild summaries from the station records and compare code, inputs and tables to the [file digests](receipts.json). Rebuilding the public summaries needs no native model. The native time series and private histories are excluded.

~~~sh
ruff check --no-cache --select F,E9 *.py
python -B bench.py
python -B recheck.py --public
python -B separate.py --public
python -B review_south.py --public
~~~

To repeat the actual transport calculations, use only trusted private histories and the pinned native runtime from the [source experiments](../bay_supply_origin_20261229/reproduce.md). Follow the same environment setup, working in a separate copy with SCR pointing to that folder. Limit each worker to one thread. Each arm starts independently from the same prepared snapshot.

~~~sh
export PYTHONPATH="$VAL/bay_island_return_20261229:$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
for c in nov02 nov19 oct03 oct18 sep03 aug19
do
    python -B motion.py "$c"
    python -B south.py "$c"
done
python -B recheck.py --assemble
python -B recheck.py --public
python -B review_south.py --assemble
python -B separate.py --assemble
python -B separate.py --public
python -B review_south.py --public
~~~
