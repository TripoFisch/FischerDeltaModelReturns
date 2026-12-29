# Water already in the Delta and water entering from island drains

The [earlier attribution study](../bay_supply_origin_20261229/reproduce.md) found that a small amount of new drainage could have a large effect on Middle River. It also found that a whole-network removal made many other sites worse. The new questions distinguish loading, geographical placement, and water that entered earlier.

## Scope

These are conditional 2026 development replays at research source 419b6536f7ec3e92729cb34c844d877c11405913. Historical water can use later forcing. None of these is evidence of skill in a real issued forecast. No protected data were newly opened. The launch dates were August 19, September 3, October 3, October 18 and November 2 at 08 UTC and November 19 at 12 UTC. The last simulation ends December 3 at 08 UTC, giving 332 hours. The others cover 336 hours. The 43 field stations and observation acceptance rules are unchanged. The control must match the earlier simulated, observed and clock hashes. Station error is root mean square conductivity error in µS/cm, averaged equally across station and start combinations. At least 24 accepted observations are required per combination. The published QUAL replay covers three dates at seven comparable sites after excluding the displaced Emmaton operator. Holding is available on 231 of 233 scored whole windows. In the aligned-only rows the column called hold carries the model comparator. More than 5% worsening at a site or lead blocks a candidate. The seven leads overlap and cannot be counted as separate launches. Tiny changes count as directional wins but are not evidence of significance. No site was used to choose an adjustment.

### Historical chemistry

The historical data and nodal associations are in [the earlier drainage study](../land_drains/land_salt_191.md). Use only the 1985–2004 samples, combining the launch month with its adjacent months. First take the median at each pump in each year and then across pumps on the same island in that year. Record the years used and require four. The middle 50% of annual medians describes historical variability. It is not a confidence interval for 2026. Records taken while a pump was off could differ from active discharge. A modern direct chemistry check is still needed.

The median arm replaces selected concentrations. The interval arm moves only values outside the historical interval to the nearer edge. The budget arm rescales the selected historical medians in proportion to the overall excess or shortage of load at each time. The sum of positive flow times concentration from the affected ports remains fixed. This is an extreme redistribution across ports, with no guarantee that any individual island could make that trade. Every other source and every water flow stays unchanged. The two records bc_150 and bc_151 are not assigned historical drain values. An unambiguous sampled association can still share an outlet with unsampled islands.

### Physical interpretation

The [mapped entrances](../bay_montezuma_20261229/discovery-measurement.md) and [observed open-water routes](../bay_montezuma_20261229/discovery-route.md) show why the Discovery Bay model pool cannot stand in for a measured residential finger. The graph uses the modeled lengths of channels in both directions. It assigns named drain ports to their closest receiving neighborhood within 10 km. The concentration solver still uses the directional, time-varying flows. Discovery Bay uses node 197 as the graph anchor and its existing modeled pool mean as a separate diagnostic. No direct conductivity score for the interior is inferred. GLE and GLC are Grant Line Canal East and Grant Line Canal, DGL is Doughty Cut above Grant Line Canal, OBI is Old River at Bacon Island and MDM is Middle River at Middle River. Each removal leaves all water in place. Mean shift is simulated minus unmodified conductivity on matched readings. A negative shift means that removing this source freshened the station. The residual between the sum of five separate effects and the full removal is retained because limited advection is nonlinear. The pool uses all simulated reporting times.

### Older supply

Use only water from the three overlapping pairs of launches. Each starts 15 days after its predecessor. Advance the label during days 14 to 7 before the new issue, then turn all inputs off. Carry only the material on the common wet volume in every channel cell, pool and basin cell at transfer. The upper alternative assigns the earlier concentration to all common wet locations even when the later volume is larger. Storage-free junctions are reset at handoff. Compare the station clocks to the verified direct runs. Each segment must pass a normalized budget residual below one part per million and nonnegative finite samples. No changes are applied to a failed result. Negative, incomplete or unclosed tests are identified and excluded from scientific inference.

The initial August segment failed its strict numerical gate. The diagnostic run retains all three source checks at that gate. The separate November and October linked tests first stopped at the residual gate. The script now retains failed runs for inspection, with acceptance recorded separately. A follow-up keeps the source interval unchanged but waits one or three water steps (5 or 15 minutes) to hand off to the later simulation. The first few residual water flows are the maximum absolute inflow minus outflow at an interior junction in m³/s, including pool and basin connections. They are water-balance diagnostics, separate from the tag budget.

## Verification

Use a clean, writable copy of this study in the source tree with Python 3.11 or later. Run from inside the study directory without disabling assertions. The public reproduction uses only the standard library. It recreates summary files in place and compares evidence hashes. The historical area audit uses the supplied station crosswalk and the same region's land_units.json. The earlier simulation receipts identify the trusted private water and restart caches.

~~~sh
python -B verify.py --public chemistry history routes
~~~

The source experiments require the [prior guest setup](../bay_supply_origin_20261229/reproduce.md) and trusted locally produced water histories. Copy the scripts into a dedicated writable directory and add the previous study to PYTHONPATH for its station and source helpers. Set VAL to the absolute source tools/validation directory. Keep all existing input directories read-only. The scripts save only compact summaries in the public evidence. Intermediate cell arrays for the older labels remain private.

~~~sh
export PYTHONPATH="$VAL/bay_supply_origin_20261229:$PYTHONPATH"
for c in nov02 oct03 sep03 oct18 nov19 aug19
do
    python -B chemistry.py "$c" control median interval budget
    python -B routes.py "$c"
done
for c in nov02 oct18
do
    python -B bridge.py early "$c" rivers drains incoming
    for k in rivers drains
    do
        python -B bridge.py later "$c" "$k" common upper
    done
done
python -B bridge.py later nov02 rivers empty
python -B attention.py
python -B handoff.py 1
python -B handoff.py 3
python -B handoff.py 1 oct18 rivers
python -B handoff.py 1 nov02 drains
python -B verify.py --assemble chemistry history routes
python -B verify.py --public chemistry history routes
~~~

The initial August command was `python -B bridge.py early sep03 rivers drains incoming`. The diagnostic script replaces that failing command for reproducing the evidence. The optional earlier all-input labels were generated only for the first two pairs. No linked all-input result or younger extra pulse was required to diagnose a failed transfer. The previously measured [seven-day pulses](../bay_supply_origin_20261229/memory-records.json) remain separate.
