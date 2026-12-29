# Slow margins, residential fingers and the current across Grant Line

These are retrospective water-quality experiments on Sturgeon source 51a9632a2dc45e39ad95508689fe977878f4652a. The [previous shoreline study](../bay_bank_excursion_20261229/reproduce.md) tested two different estimates at Doughty Cut. Setting aside the entire tidal increase reduced average error at the cut and Grant Line East but hurt the first two days in August. Setting aside only water above newly flooded ground avoided that loss. Here we estimate how much of the water **already in the channel** could move slower than the main current.

## Maps and observations

The [archived station list](../bay_reaches_20261229/station-clocks.csv) distinguishes ORX on Old River above Doughty Cut, DGL in Doughty Cut above Grant Line Canal, GLE at Grant Line Canal East and GLC at the western end of the canal. The [projected station distances](../bay_reaches_20261229/analogue-points.csv) place DGL 684.276 m from junction 171 along reach 205 and GLE another 475.1832 m away along reach 206. These are numerical positions on the modeled axes. The third reach at 171 is 204. The [Grant Line field and gate review](../bay_grant_followup_20261229/operations.md) distinguishes the western meter from the eastern agricultural barrier. GLC here is the archived CDEC conductivity observation projected to 213. We do not identify it with the nearby USGS discharge station using an abbreviation. The historical gate inputs are unchanged. We have no additional gate schedule or measurement of local pumping.

The [Discovery Bay shoreline and imagery audit](../bay_montezuma_20261229/discovery-route.md) identified a center route through the western residential water, supported by a [raster sensitivity check](../bay_montezuma_20261229/discovery-route-map.json). That route and the exterior access remain unchanged. The western route lies near DBD. DBI lies near the separate eastern approach. Neither 1.255 km² for the west nor 2.387 km² over the four polygons determines the submerged volume. We do not assume a second opening through any road. The satellite and terrain checks at [Sherman Lake](../bay_sherman_followup_20261229/README.md) indicate broad open water near 297 and intermittent margins on neighboring reaches. Neither a visible water surface nor a dark aerial pixel measures the velocity profile. We do not add a channel or close an opening.

## Four changes to salt movement

The [earlier measured sections and waterline calculation](../bay_reaches_20261229/replacement.py) and [original hydraulic radius calculation](../bay_hybrid_20261228/loop_pressure.py) establish the inputs. The [section summary](profiles.json) reports the evidence available to each start. There are nine sections at Doughty Cut, twelve at Grant Line East, two at the western Grant Line site and two at Sherman Lake. All supported the earlier water range and had nondecreasing width. Two sections give little information about longitudinal variation.

### Depth across the current

For a given slope and roughness, use a local speed proportional to depth to the power 2/3. Let M(p) be the integral of depth to the power p across the channel. A cross section of area M(1) then has area-weighted first and second velocity moments proportional to M(5/3) / M(1) and M(7/3) / M(1). Replace that distribution by one moving core and a stationary margin with the same first two moments. The stationary fraction is

    1 − M(5/3)² / [M(1) M(7/3)].

This fraction is zero in a rectangular channel of constant depth and 1/16 for a linear V shape. It is an equivalent area for the velocity variation, not direct evidence of stagnant water. A small fraction can still contain appreciable volume.

[strip_depth.py](strip_depth.py) uses modeled volume divided by reach length as a mean target area. Invert [area versus level](../bay_slough_physics_20261228/resistance_hypothesis.py) by bisection. Each linear width increase contributes a uniform distribution of additional bed width over its elevation interval. Integrate the powers of depth exactly for those strips and any flat bottom. Use the median fraction across sections at 257 equally spaced area levels between minimum and maximum volume over the last 300 prelaunch water samples. Outside that range use the nearest fraction, so the equivalent volume can still change. Check interpolation against the 129 retained coarse values.

The [Doughty depth test](depth-plan.md) compares total equivalent side water, only the excess above its value at the prior low, then a constant fraction taken at the prior mean. In each case the side approaches its target over a timescale given by reach length divided by long-wave speed at mean depth. Start the delay 300 intervals before issue. On rising volume charge the margin with current water. When volume falls, return a proportional sample of the stored mixture.

### Mixing between water moving at different speeds

The [shear experiment](shear-plan.md) begins with the full depth-derived margin. After each volume transfer, decay the concentration difference about the common volume-weighted mean. Use K = 0.15 h u*, the same transverse diffusivity estimate used in the earlier study. Here h and width W are from the earlier section inventory, u* = √g n |u| / R^(1/6), n is the original Manning roughness and R the mean prelaunch hydraulic radius. The speed u uses the average of both signed section face flows divided by current modeled area. Exchange strength changes as the tide reverses. With a single slow bank the contrast decays at π² K / W². With two symmetrical banks use four times that rate. The third test uses a single bank but removes the earlier added spreading only at 205, retaining the original model’s dispersion. The transport code uses the analytical exponential over a 300-second step.

### Transfer to other waterways

In the [transfer test](reach-plan.md) keep the original width-dependent spreading on 205, 206 and 213. Treat 206 and 213 with the single-bank mixing rule while retaining the small surveyed Doughty margin. Next treat all three reaches alike. Finally apply the same law at 297 without changing its baseline dispersion. The interaction check in [response.json](response.json) subtracts the two separate changes in mean station concentration from the combined change. The common reference is the earlier surveyed Doughty combination. Do not add root mean square errors.

### Exchange along the western approach

The [residential arm test](tongue-plan.md) retains the original 37.22% front area within the 1.255 km² western polygon and the Doughty surveyed edge. Of the remaining western water, estimate the nearer corridor area using half the 3,069.72 m inner route and 88 m or 45.3 m of apparent width. The first is a mapped median and the second a narrow interior diameter. Assume equal depth. Put the remainder in an interior compartment. The third case uses two equal consecutive mixing compartments for the 88 m corridor. When the level rises, each compartment mixes arriving water with its current inventory before passing the excess toward the interior. On falling water, return the far water through the corridor in reverse. The same total volume enters and leaves the rear area as in the previous newest-water-first calculation. Its internal salinity is a model response without a new observation.

## Controls and measurement uncertainty

Hold all six development starts, issue corrections, exterior fluxes, storage, gate settings, observation masks and network hydraulics fixed. Keep the earlier independent capped margins in the short-travel reaches outside these four channels. The same regional spreading and pressure rules are described in the [previous combinations](../bay_lake_banks_20261229/reproduce.md). All side water starts at the local mobile concentration. Salt transferred to a margin is debited from the current. All budgets include the final stored tracer. Require less than 0.0001 m³ of volume discrepancy per reach and unaccounted tracer below one part per million of starting inventory.

- [Run ledger](exchange-records.json) contains hashes, starting and ending budgets, geometry, paired support and concentration errors. In the geometry record the values for 205 reflect the actual length used, including removal of the added spreading in shear_3. Travel or age estimates on a water compartment describe water parcels. A subsequent lateral tracer exchange does not imply an equal replacement of that age distribution.
- [Scores](exchange-summary.json) use 15-minute samples from August 19, September 3, October 3, October 18, November 2 and November 19, 2026. The first five runs span 336 hours each and the last 332. Score only station windows with at least 24 matched samples. Average the separate station root mean squared conductivity errors in µS/cm. The 233 station periods include eight locations withheld at initialization. The 231 last-reading and 21 historical DSM2 QUAL pairs each use their own common observation masks. In aligned rows hold is DSM2 QUAL. Elsewhere hold is the earlier reading. Seven lead windows overlap. All losses above 5% remain visible.
- [Mechanism comparisons](response.json) include contrasts with previous cases link_1, link_3 and lagoon_2, respectively the small surveyed Doughty margin, that margin plus the earlier Sherman treatment and the entire Doughty tidal increase. These comparisons all use the same 233 periods.
- [Uncertainty ledger](readings.json) retains the full-period and first 48-hour tests. If a is a reading, x the original prediction and y the trial, sum (x − a)² − (y − a)². A positive sum favors the trial. A reading change e changes this sum by −2 e (x − y). Allowing independent changes up to 1% of each reading gives worst-case magnitude 0.02 Σ |a(x − y)|. A common gain error gives 0.02 |Σ a(x − y)|. The single-reading bound uses the maximum individual term. The deletion test removes the one term most favorable to the winner. Each direction must stay strictly on its original side of zero to pass. The smallest independent perturbation capable of a tie, as a percent, is 100 times the absolute paired sum divided by 2 Σ |a(x − y)|. The summaries report the median finite percentage for each direction and any cases without a finite threshold. Counts use unrounded arithmetic. Two station runs (MRU on November 2 and SJG on October 18) have identical unrounded root mean square errors but subtracting squares first can give tiny nonzero differences. To avoid counting spurious gains or losses, exact ties by the original scoring method remain ties in the uncertainty counts. The original sums remain available. The one percent assumption illustrates sensitivity. It is not an instrument specification. These checks never alter the official errors.

## Are the nearby meters wrong together?

The separate [junction study](crossing-plan.md) uses the original modeled concentrations and observed readings strictly after launch. It does not train or change any arm. For simultaneous errors at two stations, the squared half-sum and squared half-difference add to the average squared station error. Larger half-sums indicate that the two residuals tend to move together. For the common fraction’s lower bound, decrease the absolute half-sum at each time by 0.005 times the sum of the two absolute observed readings, floored at zero. Increase the absolute half-difference by the same amount. This bound is conservative because the extreme changes need not be attainable together.

Trace each arrival backward along 205 and 206 at their modeled mean velocities. Require consistent signs in both reaches throughout transit and compatible junction faces at the crossing. Repeat using the depth-derived moving area. Use the prior and next observed quarter hour surrounding each calculated departure, with the exact matched quarter hour when it exists. Keep only arrivals supported by all alternatives. Separate those with a simultaneous third inflow from 204 at the original modeled crossing. This is a test of concentration contrasts on a possible route. Other water can enter and mix. No actual parcel or lag was measured.

[Case sums](crossings.json) and [pooled results](path-summary.json) use every eligible simultaneous pair for the common fraction, including periods with reversal. The travel test has its own smaller intersection. The November 19 start has no DGL or GLE reading and the October 3 start has just 447 matched quarter hours. A missing pair contributes no score. In that table contrast_rms is the error in the concentration difference, observed and modeled are the respective magnitudes of that difference, and pooled_rms combines the two endpoint errors. These quantities are indexed by matched samples, unlike the station-weighted transport score.

## When the shared errors persist

The [follow-up plan](cycle-plan.md) asks a second question, registered after the junction finding. On each [paired record](levels.json) take the half-sum and half-difference again. For a component e and a 25-hour block with n matched samples, use the exact identity

    Σ e² = n (mean e)² + Σ (e − mean e)².

Accumulate the first part with the number of actual readings as the weight. Its sum over blocks equals the squared mean over the supported part of the run times its sample count plus the weighted variance of the block means. Include only complete blocks with at least 80% coverage from both gauges. Check the identity separately for each component and date, including a synthetic alternating signal, constant bias, changing daily means and a missing interval. The [results](cycle-summary.json) split combined error into a shared run bias, changes of the shared block means around it, persistent differences between the stations and within-block fluctuations. The mean bias in the ledger is modeled minus observed conductivity, averaged across the two gauges.

A [second origin and a different block length](cycle.py) test how much the answer depends on grouping. The denominator changes because complete blocks and missing samples differ. Omitting each launch tests dependence on individual cases. It cannot make any of those cases independent. A block mean may contain unresolved tides, clock errors or measurement drift. No concentration is corrected using the estimates.

## Reproduction

Use Python 3.11 or later with assertions enabled. Set VAL to the absolute tools/validation folder in the full checkout. In a writable copy use the compact public ledgers to rebuild the checks against [the pinned digests](receipts.json). This needs only standard Python libraries besides the optional code checker.

~~~sh
ruff check --no-cache --select F,E9 *.py
python -B verify_margin.py --public
~~~

To rerun the transport use the trusted [native source environment](../bay_supply_origin_20261229/reproduce.md), NumPy, prior read-only water histories and the compiled survey archives. Copy only the ten Python scripts into a new scratch directory and set SCR there. Limit each worker to one thread. No raw restart, gauge or simulation series is included here.

~~~sh
export PYTHONPATH="$VAL/bay_bank_excursion_20261229:$VAL/bay_lake_banks_20261229:$VAL/bay_lake_pressure_20261229:$VAL/bay_lake_motion_20261229:$VAL/bay_island_return_20261229:$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
python -B bench_margin.py
python -B margin_trial.py all nov02 nov19 oct03 sep03 oct18 aug19
python -B crossing.py
python -B levels.py
python -B verify_margin.py --assemble
python -B verify_margin.py --public
~~~
