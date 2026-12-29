# Salt spreading and water retained at the edge of a channel

These tests ask two questions. Do two changes with different local effects work together on the same water? Can a rule based on shoreline sections transfer to other waterways without using any of their gauge errors to select locations?

The research source is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The underlying Sturgeon water and concentration histories come from the same six development cases as the [previous transport experiments](../bay_lake_pressure_20261229/reproduce.md). The trials preserve all original hydraulic flow, water volume, launch conductivity and incoming chemistry. None establishes how a change to the hydraulics would affect the tide, gate operation or discharge. These are reconstructions with some inputs available only later.

## The sites

- [DWR field evaluation and operating records](../bay_grant_followup_20261229/operations.md) distinguish the eastern agricultural barrier from the western canal intake and identify tidal storage in the cuts. Use channel 205 at Doughty Cut, 206 at Grant Line East and 213 at Grant Line Canal. The production channel labels do not reveal observed flap positions or actual intake flow.
- [Discovery Bay shorelines, map and aerial evidence](../bay_montezuma_20261229/discovery-route.md) place the far western residential fingers on a different open-water approach from the marina. The mapped route runs about 3.66 km. The previous study found a median interior diameter of 88 m and a narrow interior diameter of 45.3 m. The sensor inside a finger need not represent the exposed pool concentration. Keep the existing opening at node 197.
- [Sherman Lake field, image and section evidence](../bay_sherman_followup_20261229/README.md) suggests differing velocities across the broad water in 297. Use the previous image contrast of 1,560 m within an apparent 1,900 m to estimate a possible velocity variance. No water is removed from circulation in this reach.
- For the independent waterways use the archived [section inventory](../bay_reaches_20261229/analogue.py) and [survey procedure](../bay_reaches_20261229/replacement.py). The CSV data and their checksums are identified by case in the [digests](receipts.json). These sections are compiled geometry. They cannot establish what fraction of a newly flooded edge currents actually bypass.

## Six tests

### 1. Combine immediate filling with added spreading

The [pairing test](pair-plan.md) starts with the [earlier South Delta pair](../bay_lake_motion_20261229/south-plan.md). At Doughty Cut, the side holds water above the minimum in the last 25 hours before issue, down to zero if the water recedes below that reference. The bank returns a proportional sample of its contents. The far western residential arm holds 1.255 × (1 − 0.3722) / 2.387 of pool volume at each step. Recently deposited water returns first, like water near the entrance of a blind finger. Initial water in both compartments has the same concentration as the local water.

The [previous spreading test](../bay_lake_pressure_20261229/width-plan.md) treated the variation of width between surveyed sections as a proxy for velocity contrasts among water paths. For coefficient of variation C and signed local velocity u, estimate the missing velocity variance as C² times mean(u²). Estimate u from the average of the two face flows divided by modeled area. Use only 300 five-minute intervals ending at launch. Multiply the variance by a memory time T and a spectral factor, then divide by mean absolute speed to obtain an added length. The spectral factor averages 1/(1 + (ωT)²) across the Fourier components of u weighted by their squared amplitudes. It discounts motion that reverses before the velocity contrast decays.

Three timescales are the time to travel one width, the time to travel one mean section interval and the reciprocal angular frequency of a 12.4206012 hour tide. The original dispersivity is retained, so part of the effect may be double-counted. Only 205, 206 and 213 receive extra spreading in this test. All three sets of length changes are checked numerically against the earlier standalone calculations.

### 2. Allow a delay between the bank and the channel

The [wave combinations](wave-plan.md) start with the same two side reservoirs. Instead of following rising water immediately, each side volume S approaches the current equilibrium volume E according to dS/dt = (E − S)/T. This is a model of pressure response driven by changes in the simulated total volume. It does not measure pressure. The [previous pressure test](../bay_lake_pressure_20261229/delay-plan.md) defines three cases.

| Alternative | Side response | Extra spreading timescale |
|---|---|---|
| 1 | Propagation over the mapped reach length at long-wave speed | Travel one channel width |
| 2 | Surface area divided by an estimated opening width and wave speed | Travel one section interval |
| 3 | Two sequential responses, each taking half the estimated time, with a narrower western opening | Reciprocal tidal angular frequency |

The two stages govern the pressure signal only. There is one water inventory. Check the volume, timing and release rules against the matching standalone delays.

### 3. Keep Sherman Lake active

The [lake and South Delta combinations](delta-plan.md) take each wave case above and add the corresponding [Sherman velocity memory](../bay_lake_pressure_20261229/shoal-plan.md). The first case uses a single tidal frequency, the second the prelaunch velocity spectrum, and the third the spectrum with an independently estimated turnover time. This limits the spreading contribution of reversing flow at Sherman Lake. The comparison distinguishes the response at Emmaton, Collinsville and Antioch from the responses farther south.

### 4. Transfer sloping banks to other waterways

The [shoreline test](banks-plan.md) excludes 205, 206, 213, 297 and the residential pool. The earlier supported flag requires flow reversal in a reach with multiple cells, at least 10% of intervals in the less frequent direction, and three or more survey sections supporting the preceding volume range. Use all supported channels with positive widening under each choice. No station list or conductivity score selects the recipients.

Let f be the fraction of high-water width absent at low water. The channel core occupies 1 − f in units of that width. A bank that widens linearly with depth adds a triangle of area f/2 per unit level rise. Its fraction of the added cross section is

    (f/2) / (1 − f + f/2) = f / (2 − f).

Multiply that fraction by total volume above the archived prelaunch low, never below zero. The three alternatives use the least widening among sections, the median widening and an immediate shelf occupying fraction f of the increase using the median widening. Thus the first two use triangular edges and the third is rectangular. For each choice the archived low is checked directly against the final 300 recorded prelaunch water levels represented by their volumes. The same fraction applies above the earlier high, which extrapolates the sectional change. Each transport cell stores its own concentration.

### 5. Transfer the extra spreading

The [independent transfer](transfer-plan.md) uses the same recipients as the median wedge test. It applies the one-width length rule with local geometry and speed. The first case takes only the pre-existing narrow subset. This requires a width coefficient of variation at most 0.10, the original simple connectivity checks and no open or boundary ends. The second applies to all eligible channels. The third combines that same addition with the median triangular edges. Comparison with both separate effects uses identical launch and observation support. There are no new dates, so this spatial transfer does not measure performance on future seasons.

### 6. Choose between spreading and storage using travel distance

The [excursion screen](excursion-plan.md) was added while the preceding simulations were running, before reviewing the matched errors. The earlier inventory integrates speed over each uninterrupted episode of positive or negative flow during the 25 hours before launch. Take the shorter of the maximum distances in the two directions. If this reaches the mean section spacing, apply the one-width addition on that reach. Otherwise apply the median triangular wedge. Compare each group alone and the combination, keeping the two assignments disjoint. The spacing depends on survey density, and a channel with limited sampling can appear different from one surveyed more often.

See the [individual records](distance-records.json), [matched scores](distance-summary.json) and [group checks](distance-response.json). Here relative refers to the corresponding unscreened broad spreading, median wedge and joint cases, respectively.

## Conservation and scoring

All side cases withhold existing water from longitudinal transport. At each 300-second step the mobile water carries the new total volume less the previous side inventory. When the side grows it takes the difference at local mobile concentration. When it shrinks it returns the corresponding water and stored tracer. There is no net source. The full salt budget includes water held on the side at both ends of the experiment. The network scalar residual divided by starting inventory must stay below one part per million. Maximum absolute volume discrepancy must stay below 0.0001 m³ per reach. The [standalone checks](bench.py) test known simultaneous transfers, steady tracer in unequal cells, repeated inundation, exact triangle area and all six survey selections.

The six starts are August 19, September 3, October 3, October 18, November 2 and November 19 of 2026. The first five span 336 hours and the last 332. Samples are 15 minutes apart. Each eligible gauge and start counts once, with at least 24 matched samples per interval. Mean error is the average of individual root mean squared conductivity errors in µS/cm. Eight of 43 possible gauges were withheld from initialization. The seven lead windows overlap. Repeated tides and neighboring stations are correlated. The printed decimals allow comparisons of numerical output and do not state sensor precision.

- [Record ledger](exchange-records.json) gives observation counts, prior bias, signed concentration change, root mean squared errors and mass checks. Audit fields distinguish storage from parameter records with zero inventory.
- [Regional tables](exchange-summary.json) give seven lead comparisons, all losses above 5%, and like-for-like DSM2 QUAL scores restricted to its existing matched records. The hold field in aligned rows denotes DSM2 QUAL. Elsewhere hold denotes persistence of the earlier gauge reading.
- [Response tables](response.json) compare each alternative with the earlier South Delta pair in the relative field. For each combination, component a is storage or the preceding wave combination. Component b is a width change or the previous Sherman-only response. For the regional transfer these are the median wedge and all eligible width changes respectively. Interaction is the change in mean modeled concentration less the sum of the individual changes at the same station and start. Root mean squared errors cannot be added this way. A gain at a station does not identify the location responsible for it.

## Reproduction

Work in a temporary writable copy with VAL set to the absolute tools/validation directory. Use Python 3.11 or newer with NumPy and assertions enabled. These public commands use previously published compact records and verify the code, inputs and rebuilt tables without accessing native solver histories.

~~~sh
ruff check --no-cache --select F,E9 *.py
python -B bench.py
python -B check_banks.py --public
python -B verify_distance.py --public
~~~

For the transport experiment, use the trusted native runtime and histories from the [source study](../bay_supply_origin_20261229/reproduce.md). Set SCR to the writable working copy. Keep all other inputs read-only. Limit each worker to a single thread. Start every candidate from an independent copy of the original launch state. The private water histories are excluded from the public results.

~~~sh
export PYTHONPATH="$VAL/bay_lake_pressure_20261229:$VAL/bay_lake_motion_20261229:$VAL/bay_island_return_20261229:$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
for c in nov02 nov19 oct03 oct18 sep03 aug19
do
    python -B pairing.py "$c"
    python -B bank_wedge.py "$c"
    python -B transfer.py "$c"
    python -B excursion.py "$c"
done
python -B check_banks.py --assemble
python -B check_banks.py --public
python -B verify_distance.py --assemble
python -B verify_distance.py --public
~~~
