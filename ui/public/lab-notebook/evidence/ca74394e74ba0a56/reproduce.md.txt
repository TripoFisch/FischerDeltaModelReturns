# How much rising water can a shoreline keep out of the main current?

The [earlier tidal travel test](../bay_lake_banks_20261229/excursion-plan.md) found a small average improvement when water moving less than one survey interval could linger along widening banks. This study replaces a simple triangular bank with the actual shape of the compiled sections. It also asks how much the earlier result depends on survey spacing, a single large waterway or a particular line drawn through a residential lagoon.

The model source was 17a83e937d5fdd7b732e168197863c0315de07a4. The same six development cases, fixed flows and volumes, launch concentrations, gates, stations and observation times are used in all comparisons. Some inputs are retrospective. The trials can test salt movement on the existing water histories. They cannot show how changing the hydraulic geometry would alter water levels, flow, upstream supply or gate responses.

## Independent waterways

Use the prelaunch [channel inventory](../bay_reaches_20261229/analogue.py) and [survey support calculation](../bay_reaches_20261229/replacement.py). A supported reach has multiple cells, both flow directions with the less frequent direction in at least 10% of intervals, and at least three cross sections covering the preceding range of water volume. Retain those with positive median widening. Leave out channels 205, 206, 213 and 297. Reserve those four and the Discovery Bay pool for the local tests.

For each reach find the longest uninterrupted trip in either direction by integrating velocity in the 25 hours up to issue. Use the shorter of the two distances. The basic test requires it to be less than reach length divided by the number of section intervals. This rule was chosen after earlier work with the same dates. It does not use later station errors in selecting the waterways for a particular start.

At each cross section use mean reach area A, modeled volume divided by length. Integrate waterline width over elevation using the archived [area routine](../bay_reaches_20261229/admittance.py). Interpolate width W on that area axis. The low reference width W₀ is the width at minimum volume in the final 300 five-minute samples ending at issue. The margin can take the water added above newly flooded ground. Over a level rise, the share of newly added water over ground that was dry at the low is estimated as

    max(0, 1 − W₀ / W(A)).

Integrate this fraction by the trapezoid rule over 256 equal volume increments up to the prelaunch high. Compare the resulting volume with 128 increments. The [profiles](profiles.json) give that comparison for every evaluated reach. The four section medians in order are elevation at low and high, then waterline width at low and high, in metres. Elevation uses the archived local datum. The estimates describe each section under the same mean area assumption. There is no independent survey of exchange rate or of which water remains still.

- [Surface shape](surface-plan.md) tests the minimum cumulative side volume across sections at each level and then the median. Both assign zero below the prior low and hold the amount fixed above the prior high. The third alternative continues the median with its last slope above that high.
- [Distance scale](scale-plan.md) keeps the capped median rule. Replace the distance cutoff with half of one section interval, twice that interval or mean waterline width. These are tests of the selection rule. They do not add or remove survey data.
- [Largest banks](volume-plan.md) separates the reach with the largest predicted high-water side volume from all other eligible reaches. The third alternative uses just enough of the ranked reaches to hold at least half the summed volume. Rank on each start's earlier tide. Individual highs need not be simultaneous.

The independent margins fill at the current mobile concentration and release their own mixed water when volume drops. Divide reach storage equally among transport cells. Each keeps a separate inventory. Hold back the prior stored volume during longitudinal transport and then move only the amount required to match the new storage. All release and uptake stay within the reach. Initial side water has the same concentration as the cell. The ledger includes side inventories at launch and at the end.

## Discovery Bay, Grant Line and Sherman Lake

Both local tests retain the independent capped median rule. They add the [previous one-width spreading and wave calculation](../bay_lake_banks_20261229/reproduce.md) for Doughty Cut, Grant Line East and Grant Line Canal. Keep the [existing openings and operating assumptions](../bay_grant_followup_20261229/operations.md). The changes to spreading come from the variation in widths along the channel and the frequency content of modeled velocity before launch.

The [lagoon experiment](lagoon-plan.md) changes the split of the western residential arm using the [three mapped front areas](../bay_montezuma_20261229/discovery-route.md). In order the front fractions are 30.22%, 37.22% and 63.06% of 1.255 km². The rear compartment takes the remaining area divided by 2.387 km² times the total volume, assuming equal depths. The western opening remains at node 197. Newly entered water returns first. Doughty Cut holds the full amount above its prelaunch low and gives back mixed water.

At both local sites the stored amount approaches equilibrium by a first-order response. Its timescale is the mapped length divided by the shallow-water wave speed at the prior mean depth. The western path is 3,658.19 m. Follow modeled volumes with a 300-step lead-in including both endpoints. These long-wave times are proxies. The two sites do not supply simultaneous measurements of inside and outside pressure.

The [Doughty and Sherman experiment](link-plan.md) returns to a 37.22% front. At channel 205 replace the full incremental equilibrium with the median section estimate, first capped and then extended above the prior high. The third case returns to the cap and adds [Sherman Lake’s first reversing-current treatment](../bay_lake_pressure_20261229/shoal-plan.md). That treatment uses [imagery and sections](../bay_sherman_followup_20261229/README.md) as evidence of variation in velocity across reach 297. The [pressure response](../bay_lake_pressure_20261229/bank_response.py) uses 301 values for the original full increment and delay history. The section estimates consistently use the last 300 values for their area bounds.

## Reading the comparisons

- [Records by case](exchange-records.json) include the six original controls and 15 alternatives. History starts are August 19, September 3, October 3, October 18, November 2 and November 19, 2026. The first five cover 336 hours each and the last 332 hours. All samples occur at matched quarter hours. Report each station and start with at least 24 readings in a given window. Full-period scores are the mean of 233 separate root mean squared errors in electrical conductivity, in µS/cm. Extra decimal places distinguish numerical outputs. They are not a statement about field instrument precision.
- [Matched comparisons](exchange-summary.json) retain eight stations omitted from initialization among 43 possible sites. The tests include 231 comparisons to keeping the earlier reading and 21 matched comparisons to historical DSM2 QUAL. In the aligned rows hold means DSM2 QUAL. Elsewhere it means the last measurement. Mean error and the number of stations won answer different questions. Seven overlapping windows include repeats of the same readings.
- [Mechanism checks](response.json) compare against the earlier short-excursion wedge in relative, the new capped median in relative_surface and the corresponding earlier local combination in local. The central comparison uses the middle lagoon split. The interactions table subtracts the two separate changes in mean concentration from their combined change. These pairs are the largest margin and all remaining margins, the independent margins and the earlier South Delta wave treatment, then the new capped Doughty combination and the separate Sherman response. Root mean squared errors cannot be added that way. Pool changes compare the exposed water and the recombined pool to the original model, without a new observation of either.
- Require exact control agreement and nonnegative concentrations. Reach volume error must stay below 0.0001 m³ and the unaccounted network tracer fraction below one part per million. No extra correction is permitted after launch. A station loss above 5% in any window blocks advancement. A small average improvement on these familiar starts needs independent support before deployment.

## Integrity check and repeat

The first run of the second Doughty alternative extended the last slope above the high at every selected margin. That violated the registered requirement to change only channel 205. The independent check on identical bank volumes caught differences in all six starts. The invalid run averaged 433.900 µS/cm and cannot answer the registered question. The corrected assignment retains the cap outside channel 205. Rerun the six starts with only that correction and check the bank inventories again. The public ledger contains only the corrected comparison. The repair mode on section_trial.py repeats just that arm.

## Reproduction

Use Python 3.11 or newer with assertions enabled in a writable scratch copy. Set VAL to the absolute tools/validation directory of the full repository. For the public score and integrity checks, keep the supplied compact records, section summaries and [digests](receipts.json). This verifies the public evidence without accessing model state files.

~~~sh
ruff check --no-cache --select F,E9 *.py
python -B verify_case.py --public
~~~

For new integrations use the trusted native research environment, NumPy, the frozen section tables and private water histories described by the [source study](../bay_supply_origin_20261229/reproduce.md). Use an empty scratch directory with the five Python files in this study. Set SCR to that location, keep all input files read-only and limit each process to one thread. The bench checks a bank with analytically known submerged area, zero uptake on a vertical wall, resolution convergence and behavior outside the prelaunch range.

~~~sh
export PYTHONPATH="$VAL/bay_lake_banks_20261229:$VAL/bay_lake_pressure_20261229:$VAL/bay_lake_motion_20261229:$VAL/bay_island_return_20261229:$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
python -B benchcase.py
python -B section_trial.py remote nov02 nov19 oct03 oct18 sep03 aug19
python -B section_trial.py local nov02 nov19 oct03 oct18 sep03 aug19
python -B verify_case.py --assemble
python -B verify_case.py --public
~~~
