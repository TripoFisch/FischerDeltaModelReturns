# New Hope in 1986 — was the floodplain really draining faster?

**The water-covered area can retreat more than twice as fast with no change in volume lost per day.** As water descends across the mapped terrain, a small change in elevation exposes broad areas of shallow ground. Comparing the two April intervals on the very same patches of ground, one satellite water flag suggests a slight acceleration and another suggests a slight slowdown. The evidence cannot identify a change in pump operation.

The earlier shift after 21 March is much larger. We tested rain, solar evaporation, gravity, pressure-sensitive removal and inward river supply. No new discharge law cleared both April shoreline checks. All calculations remain historical research. The unexplained net loss must never be charged to a basin as measured pumping in addition to its individual losses.

## Which measurements actually overlap?

The [inventory](inventory.json) binds the [mapped terrain and prior camera method](../hope216_rebank_20261230/README.md), [earlier weather and pressure study](../delta_flood_scenes_20261230/README.md), [documented levee incident and outlet evidence](../new_hope_history_20261230/README.md) and [1986 scenes and station datum](../new_hope_events_20261230/README.md). All inputs came from the previously opened local research archive. This study made no requests to a public service.

- Two dry Landsat 5 pictures in 1985 screen out persistent wet ground. Broad development pictures cover 14 and 21 March, 6 and 22 April and 8 May 1986. The disputed partial 30 March picture was excluded. QA_PIXEL and LEDAPS come from the same instrument. Their common labels can both be wrong. The spectral cross-check is available on 6 April only among the April targets.
- [CDEC BEN](https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=BEN&SensorNums=1&dur_code=H&Start=1986-02-10&End=1986-05-31) is about 2.44 km from the mapped levee incident. Convert the archived stage by subtracting 0.75 ft and multiplying by 0.3048. Take readings with matching observation stamps, no flags and numeric values within the preceding study limits. Chronology uses nearest hourly readings at the actual overpass times on a fixed UTC minus eight clock. The first three intervals lack 0, 16 and 74 hours respectively. A check from midnight to midnight reproduces 168/168, 368/384 and 310/384 readings.
- [NOAA daily weather](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) at Sacramento Airport, USW00023232, 30.7 km away, recorded 21.3, 8.1 and 15.0 mm respectively. The prior [Daymet estimate](https://doi.org/10.3334/ORNLDAAC/2129) at 38.23° N, 121.48° W has 21.04, 15.47 and 18.9 mm. Count the days after the first through the last and use exact elapsed seconds for equivalent rates. Daymet may share station data. The airport series ends on 25 April. Neither source supplies local evaporation here.
- The records reviewed give no paired 1986 inside and outside water levels, district pumping times, pump flow or power, groundwater exchange or contemporaneous bed survey. The later station inventory cannot establish which facilities operated. The current 33.74 km² mapped footprint, including the connected margin, is a geometric proxy. The area calculation uses each survey rectangle once, capped by its spill connection where applicable. Project it onto each 30 m image pixel by overlap. The camera and storage calculations use their respective horizontal area conventions.

## The April reversal is smaller than the distinction between labels

The [signed volume balance](budget.json) preserves separate fits on alternating spatial halves and retains differing clear-pixel support in successive fits. The volume at a given level is the total of positive depths times horizontal area above the effective bed. The wet area is the slope of that volume curve. Losing volume has positive sign here.

| Interval | Net loss on half 0 | Net loss on half 1 |
| --- | ---: | ---: |
| 14–21 March | 0.13 m³/s | 2.42 m³/s |
| 21 March–6 April | 8.85 m³/s | 8.50 m³/s |
| 6–22 April | 8.64 m³/s | 8.72 m³/s |

On 21 March the two consecutive image fits give slightly different estimates on the same half, differing by 1.86 and 1.33 cm. Moving the shared March level down 15.76 or 10.98 cm would remove the respective jumps. On 6 April an adjustment of just +0.77 or −0.80 cm would erase each half's apparent reversal. These are sensitivity thresholds. There is no corresponding field accuracy measurement. Even an independent ±1 cm experiment allows either April sign. Shifting the terrain and all levels together has no effect.

[Use the same ground on every date](common_volume.json) and withhold any assumption about the disputed pixels. With a majority threshold the 31,679 jointly clear footprints imply a change in the second interval mean of +0.039 to +0.048 m³/s from QA and −0.028 to −0.026 m³/s from LEDAPS. Just six or seven extra count differences per picture would permit an unchanging rate. Leaving disagreement unresolved permits 8.58–9.01 m³/s on pooled counts.

The [stricter check](hypsometry.json) requires one water level common to both halves at each time. Compute the critical volume at which each pixel first exceeds the occupancy threshold. A wet count between two agreed limits gives an interval of possible volumes. Intersect the intervals across halves, then require one straight declining volume line through all three. This procedure still permits **8.73–8.89 m³/s**, or 8.75–8.88 after excluding a two-pixel invalid-edge margin. The fixed engineering comparison of 300 ft³/s, 8.495 m³/s, would need up to 93 extra count differences per half per date on the main test. With a quarter-pixel threshold, even that rate is feasible on the unbuffered comparison. Under the tighter buffer that threshold needs an additional 12 counts for any constant rate. These are geometric consistency ranges with no probability interpretation.

One illustrative trajectory in the joint majority range gives areas of 23.98, 18.59 and 6.08 km². At one steady net decline that means **0.337 then 0.782 km² exposed per day**. The middle camera footprint lies 3,167 pixels above a linear area decline. QA and LEDAPS give 3,168 and 3,142. Even that close count agreement leaves 935 wrong locations under QA on the middle date. The trajectory uses all three pictures, so it is a consistency check only.

## What external conditions could explain

The [gravity check](gravity.json) gives an outlet an unlimited path, zero friction and the minimum sampled BEN elevation throughout each interval. Even then it cannot account for 11.75–12.23 million m³ in the first April interval or 8.85–8.86 million in the next. Crediting every missing second with an arbitrary low receiver and a maximum 780 ft³/s would still leave about 2.97 million m³ in the second case. Ideally lifting only the portion below minimum receiver level would take about 21 kW on average during the latter interval. This is conditional hydraulic work. The receiver could be elsewhere or have lower unrecorded tides, and the water could leave by other means. The [earlier engineering scales](../new_hope_outlet_20261230/README.md) only define sensitivity cases. No new observations at another emergency site were opened.

For [solar evaporation](energy.json), use the FAO-56 daily extraterrestrial radiation equations in [solar_budget.py](solar_budget.py) and 2.45 MJ per kilogram. Give the evaporation hypothesis all the incoming solar energy at the top of the atmosphere, an additional whole day, and even the heat released if the starting volume cooled by 10 K. Allow previous evaporation down to zero. Allow rain volume between zero and the whole mapped area times the daily amount, separate sources, and shifts of one calendar day. On the initially wet area, other removal still has to vary by at least 3.39 or 1.17 m³/s across the three intervals on the two halves. Using the entire mapped footprint as the evaporating surface relaxes the second limit to zero. None of these are observed energy fluxes. Advection and other atmospheric energy inputs are outside this calculation.

The [inward supply test](return_paths.json) lets a constant gross removal compete with seepage proportional to head, submerged inflow proportional to the square root of head, or spill above a raised threshold. A linear program minimizes the largest interval mismatch. Missing hours span the observed river range in that interval, an assumption rather than a bound on unobserved extremes. The linear seepage response can fit some combinations. If the interior level can take any value between its endpoints at every hour, it can fit every combination. This relaxation need not describe a possible history. The opening and raised-threshold laws could not fit all three under a linear volume path.

## What transferred to another date?

For each [first comparison](shoreline.json) and [dynamic refit](dynamic_shore.json), use the preceding pair for training and score the opposite spatial half. Reverse the halves and count excess wet plus missed wet on the same available pixels. Compare later airport and Daymet rain separately. Divide image duration into equal calendar-day fractions and distribute each day's rain uniformly over its fraction. Integrate to BEN sample boundaries and use at most 1,800 seconds per step, repeated at 900 seconds. Fill missing receiver samples at the midpoint of the observed range as a named case. The first comparison also tests both extremes and two relative level shifts. A net control never receives a second rain correction. Measured later river and rain inputs make these **hindcasts**.

| Method | 6 April errors | 22 April errors |
| --- | ---: | ---: |
| Previous net loss | 4,837 | 1,651 |
| Fixed 300 ft³/s | 951 | 1,349 |
| Previous gross loss with airport rain | 4,221 | 1,447 |
| Quadratic pressure response with airport rain | 1,235 | 1,374 |
| Same response fitted with the dynamic balance | 1,170 | 1,316 |
| Inward linear response with the larger gross sink, dynamic fit | 1,078 | 1,367 |

The pressure rule decreases as the square root of one minus positive lift divided by shutoff lift, with a lower limit of zero. The power alternative is inversely proportional to positive lift. Both have a 780 ft³/s upper scale. A submerged entry and a spill law test different exponents and thresholds. Inward supply at each step cannot raise the pool above the assumed external level. The smaller fixed gross sink is too low to reproduce the training interval ahead of 22 April even with no inward flow. All 12 such dynamic fits are flagged. No law improved on both controls across both dates and error directions. On 22 April the best airport pressure result included 1,017 false wet pixels against the fixed case's 684.

[Inverting preceding counts](area_scores.json) reduces the previous-rate errors to 4,115 and 1,418 but still loses to the fixed case. A [one-picture start](single_scores.json) using only locations where two buffered classifications agree reduced the two fixed-scale totals to 941 and 1,257. It increased excess water from 519 to 527 and from 684 to 860. Estimating only from disputed-label bounds included the later total on both April dates but failed to include the small May remainder. A scoring assumption that three optical products existed on both April dates was caught and corrected before output. The second date has two.

## Why the last picture behaves differently

In the [interpolation check](middle_scores.json), infer volumes from two pictures and withhold the one in between. Score its other spatial half, then repeat with the halves reversed. The future endpoint makes this a retrospective check.

| Withheld view | Linear volume | Linear elevation | Linear mapped area | Linear camera count |
| --- | ---: | ---: | ---: | ---: |
| 21 March | 1,773 | 1,928 | 1,996 | 1,985 |
| 6 April | 954 | 2,310 | 3,840 | 3,597 |
| 22 April | 6,556 | 3,500 | 2,938 | 4,144 |

The ordering of linear volume versus the alternatives survives different occupancy thresholds. The final endpoint is nearly dry. A straight line right up to that photograph forces a slow drawdown, although removal can slow much earlier once the basin has little water left.

The [depletion test](depletion_scores.json) starts on 6 April with the preceding pair. The net rates would take 19.7–21.0 days to reach a small residual implied by the final picture, while that picture arrived 32 days later. That final value is used solely as a possible stopping floor in the hindsight case. Its implied volume differs greatly between spatial halves. The prior-only calculation caps constant loss at the water actually available. Without taking in the 22 April picture it gives 1,418 errors then 32 on 8 May. With an equal initial removal, proportional losses based on current area give 4,066 then 2,989 and those based on current volume give 5,712 then 5,786. A late residual cannot tell us when a pump ran or whether isolated pools remained.

## Independent Delta control

The [USGS flowmeter record](https://pubs.usgs.gov/of/1997/0350/report.pdf#page=10) at Twitchell Island concerns farm drainage. It has 66 usable interval differences over 496 days in 1994–95. Keep the preceding study's exclusion of the ambiguous last date, unsupported opening total and missed readings. The [precision check](precision.json) found 29 strict turning points in the reported rates. At 18 of them the east meter had an unchanged zero or positive status across all three intervals. Five of 12 east transitions were opposite to the total change. The two components changed in opposite directions on 28 of 65 comparisons. Nineteen turns remained under independent ±2% volume perturbations. With ±12-hour uncertainty at each shared reading time as well, none was guaranteed. These are sensitivity scenarios. No meter specification is applied to satellite labels.

With the previously archived NOAA Antioch rain and the [3,636-acre district scale](https://www.rd1601.com/About-Us), 35 of 63 changes still exceeded a generous direct-rain adjustment allowing a separate fraction from zero to one for each interval. Irrigation, delayed routing and timing remain unknown. The [past-only meter check](supply.json) showed a slight gain after extrapolating an east component transition, from 0.08485 to 0.08383 m³/s mean absolute error on 62 targets. Restarting the calculation at missed readings reversed the result, from 0.08077 to 0.08392 on 51 targets. No rule passed. Do not transfer farm settings to an emergency.

## Reproduce offline

Every question has a separate dated plan in this directory. Run with assertions enabled, the prior geospatial environment and the versions in [checks.json](checks.json). The verifier pins earlier scripts and observations, runs each computation one at a time, checks its recorded output and cross-checks temporal support and independent budgets. It makes no downloads.

- SURVEY_CACHE is the existing external New Hope survey cache described in the [mapped geometry guide](../hope216_geometry_20261230/README.md).
- EVENT_CACHE is the existing New Hope event cache, including H.source, terrain, the scene catalog and earlier QA and LEDAPS windows. See the [prior overlay instructions](../hope216_rebank_20261230/README.md).
- Its sibling floodfront contains the previously verified 6 April green and shortwave infrared arrays. Its sibling floodscenes contains USW00023232.csv and daymet.csv from the [weather study](../delta_flood_scenes_20261230/README.md). The other siblings are hopehistory with usgs.pdf and islandpump with USC00040232.csv, as described in the [meter guide](../delta_island_pump_20261230/README.md). Keep these raw files outside the repository.

```bash
D=tools/validation/hope216_outlets_20261230
python -B "$D/verify216.py" "$SURVEY_CACHE" "$EVENT_CACHE"
```

The scripts and compact receipts are historical diagnostics. No production switches, site coefficients, forecast releases or model defaults change. To distinguish mechanisms next time, collect synchronized water levels on both sides of a known outlet, a surveyed elevation reference and discharge totals for each parallel path with time of reading. Continue through first exposure and any persistent low pools.
