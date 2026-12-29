# Where the Grant Line conductivity comes from

The [earlier paired analysis](../bay_margin_path_20261229/reproduce.md) separated a persistent error at both stations from changes in the difference between them. The common 25-hour means accounted for about 91% of their combined squared error. We now ask whether those levels could respond to changing the inventory already in the Delta, the subsequent supply of salt, or both.

## Scope and evidence

These are development replays on Sturgeon research source a175fc13f535c891673f08b5001414119d88f102. Use the six 2026 starts from the [archive protocol](../bay_reaches_20261229/reproduce.md). They are August 19, September 3, October 3, October 18 and November 2 at 08 UTC and November 19 at 12 UTC. The first five cover 336 hours and the last covers 332 hours. The water histories can contain forcing known later. None of the results establishes issued forecast performance. No additional protected dates, station series or observations were used.

DGL is Doughty Cut above Grant Line Canal. GLE is Grant Line Canal East. The numerical station locations lie on opposite sides of junction 171. ORX on Old River and GLC toward the western end of Grant Line provide two comparison pairs. See the [station crosswalk](../bay_reaches_20261229/station-clocks.csv), [projected positions](../bay_reaches_20261229/analogue-points.csv) and [barrier review](../bay_grant_followup_20261229/operations.md). These comparisons do not measure pump or gate operation. The station readings are electrical conductivity in µS/cm. This is a proxy for dissolved salt. A transport budget of concentration times volume does not give kilograms of chloride.

[Water supply](water_supply.py) uses identical five-minute water histories and quarter-hour sampling. The unperturbed control must reproduce the archived concentrations exactly. Every case checks the flow, times, observations and control hashes from the [previous input test](../bay_supply_origin_20261229/loading-records.json). Never use future gauge observations to change a source or a starting value. The original guarded initialization uses only prior observations. For the tracer budget divide the absolute discrepancy by the largest of starting inventory, incoming tracer and one. Require finite nonnegative sampled concentrations and a relative discrepancy below one part per million. That numerical check says nothing about observational accuracy.

## Starting inventory and later supply

Follow the [inventory plan](memory-plan.md). Keep discharge and boundary elevations unchanged throughout. The following arms appear in [the source ledger](sources.json).

- **initial** keeps the guarded conductivity field and removes conductivity from later incoming water.
- **supplied** clears the starting field and keeps the prescribed inputs.
- **unit** clears the field and sets each external and stage input to one. This dimensionless tracer describes the response to incoming water. It does not measure the amount of new salt.
- **vernalis** retains only the San Joaquin input at Vernalis, starting clear.
- **drains** retains only named island returns beginning with dicu_drain_, starting clear.
- **other** retains the Sacramento inflow, stage boundaries and all other external sources together, starting clear. The special records at 150 and 151 belong here. A stage boundary can return water that previously left the Delta.

For each gauge pair and each nonoverlapping 25-hour block from launch, require a full block and at least 80 of its 100 quarter hours at both sites. Take the average of both stations on those timestamps. Weight means and errors across blocks by the number of accepted readings. The [summary](summary.json) gives all supported blocks, the first two and last two supported blocks per launch, and those entirely inside week two. A date without accepted blocks has no paired score. The first and last sets may overlap. Paired root mean square errors describe block means, not instantaneous readings or separate gauges.

Use the [public check](verify_supply.py) to reconstruct the earlier [shared errors](../bay_margin_path_20261229/levels.json) from the new block summaries. The inherited and supplied signals need not add to the original signal. Limited tracer advection is nonlinear. The first gap is initial plus supplied minus control. The second is Vernalis plus drains plus other minus supplied. We retain both gaps explicitly without rescaling. For each block the above counts require both the original and the indicated single component to exceed the observed level. A robust flag also requires both to exceed 101% of the observation plus the absolute first gap. That perturbation is a sensitivity check, not an estimate of instrument uncertainty. A flagged overshoot describes a particular input removal. It cannot establish that any physically possible replacement would fail.

## Connected outlets

The [corridor plan](corridor-plan.md) uses [directional travel costs](corridor.py) with no post-launch inputs. For each link calculate the mean of the two end flows divided by channel volume. For each direction separately, keep only flow pointing in that direction, setting opposite and dry steps to zero. Average over the last 300 five-minute intervals at or before launch. The reciprocal is a whole-link travel time because speed equals discharge times length divided by volume. A zero average gives no route. Search backwards from node 171 over channel links with these costs. A tide can make travel possible in either direction on different steps. This deliberately optimistic measure ignores the sequencing of reversals, storage, diffusion and pool shortcuts.

Follow the [historical drainage study](../bay_drain_history_20261229/reproduce.md) and its [sampling caveats](../land_drains/land_salt_191.md). Use only 1985–2004, the launch month and adjacent months. Take the median at each pump in each year and then across pumps on the same island in that year. Require four sampled years, a single mapped island and a named drain on the stated node. Even these can have undocumented co-users. Neither the quartiles of annual medians nor the actual sample times are evidence of modern pump chemistry.

- **interval** limits concentrations to the historical middle half at eligible donors within 120 travel hours.
- **nearby** substitutes the historical median only within 25 travel hours.
- **balanced** applies the medians out to 120 hours, rescaling them to preserve the total prescribed positive-flow load at the selected ports at each step. This is a redistribution sensitivity. It cannot prove that any two real islands can trade salt.

Zero-flow ports are unchanged. An empty eligible set leaves the original inputs intact. Paths in [the run ledger](load-records.json) start just after the donor and end at 171. A path with no intervening link starts on that junction. Synthetic nodes are recorded as text. The positive-flow load changes refer to the selected drains only.

The [station comparisons](load-summary.json) use accepted instantaneous observations, at least 24 per site and start in each of seven overlapping windows. Average root mean square error equally by supported station and launch. Holding the last observation requires a prior reading. The separate matched holding group in [the summary](summary.json) uses the same support for both models. The QUAL comparison uses only aligned records with the same quantities, dates, masks, counts and original errors, excluding the displaced Emmaton comparison. The five-day group combines days 1–2 with days 3–5 using their observation counts. The reference in aligned rows is DSM2 QUAL. Withheld means excluded from the regular initialization inputs, not an unseen forecast evaluation. Retain all regressions above 5% by station, launch and lead. Never infer significance from a win at floating-point precision.

## How near was the starting inventory?

The [spatial plan](distance-plan.md) arose after the first cases showed a difference in the reported maximum number of numerical substeps between the fresh and existing restart paths. That counter can include the prelaunch simulation. [The follow-up](distance.py) clears the conductivity arrays of a private copy of the warm state, reruns the original source chemistry and compares the result with supplied. It also assigns each channel cell the smaller of two travel times. Each includes the time from its centre to one endpoint in that direction plus the remaining cost from that endpoint to 171.

The local tag retains only the existing conductivity of channel cells within 25 travel hours. The upstream tag retains those over 25 through 120 hours, irrespective of geographical compass direction. The remote tag retains everything else, including pools and flooded areas. Water is left in place, and no new conductivity enters these three runs. Their starting inventories must sum to the original. The [spatial ledger](distance.json) retains each case. The [check](distance_check.py) omits failed budgets from the [spatial comparison](distance-summary.json) and records the three-tag sum minus initial. Travel cost describes the launch flows. It cannot date a water parcel or identify an individual island.

## Reproduction

Use Python 3.11 or later with assertions enabled. In a writable copy of this study, set VAL to the absolute tools/validation folder of the complete checkout. The public reproduction uses the standard library and the compact ledgers. It writes the summaries in the working copy and compares their SHA-256 digests with the [receipts](receipts.json).

~~~sh
python -B verify_supply.py --public
~~~

The [small numerical checks](bench_supply.py) require NumPy. The full replays require the trusted private histories, existing research environment and native runtime described in [the source protocol](../bay_supply_origin_20261229/reproduce.md). Keep all earlier inputs read-only. Copy only these six Python files into a fresh writable research directory and point SCR there. Use the pinned research paths for the rest of PYTHONPATH. No individual gauge series, restart or native code is distributed here.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
ruff check --no-cache --select F,E9 *.py
python -B bench_supply.py
python -B water_supply.py all nov02 nov19 oct03 sep03 oct18 aug19
python -B distance.py nov02 nov19 oct03 sep03 oct18 aug19
python -B verify_supply.py --assemble
python -B verify_supply.py --public
~~~
