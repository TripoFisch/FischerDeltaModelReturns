# Storm inflow between gauges: the ranking (#116)

`python -I tools/validation/storm_inflow/rank.py` on 29 Nov 2026, water years 2017 to 2026 (storms: days above each stretch's 98th percentile). The bar: the gauges' own accuracy, 10% (ref:usgs_wdr1983), and the hour within which a blend is right anyway. The method is in `README.md`; the tables below are the script's output, the rest is the reading of them.

## The answer

**Four stretches clear the bar, and they are the same kind: a lone release reach running into the Delta.** The Delta model takes its boundary flow for each from the release gauge at its top (`dsm2.toml`), so whatever joins below never reaches the Delta model at all. In the median storm that is 78% of what the Calaveras brings to the Delta, 66% of the Mokelumne's, 39% of the Cosumnes's and 25% of the Yolo Bypass's from lower Putah Creek. These are estimates from a gauged neighbour's runoff, but each still clears with a third of it (Putah only just, at 10%). They clear on what enters the Delta, not on a release's arrival: their reaches are short, so the arrival shifts there are small (Putah's is 2.1 hours, the only one over the hour).

**No stretch between two real gauges clears.** The blend is right at both ends, so the ungauged water is misplaced by part of the stretch only, and at storm flow the stretches take 1 to 22 hours to cross. Several gain a lot in storms (Cache Creek above Rumsey 44% of its storm water, the San Joaquin from Newman to Crows Landing 21%, the Yuba 18%, the Sacramento from Bend Bridge to Colusa 11%), but the misplaced share averaged along each stays under the gauges' 10%, and no arrival moves by as much as half an hour. A virtual gauge there would only add computation: the owner's case of two gauges 5 miles apart holds for every two-gauge stretch in the region.

**The lone reaches whose water a gauge further down catches do not clear either.** The American below Nimbus, the Bear below Wheatland and the Feather below Boyd's Landing gain 18 to 46% of their own storm flow, but most of it joins near their ends (the American's from Steelhead Creek and the urban creeks in its last 6 km), and Freeport or Verona holds it after. The American comes nearest: 30% short at its mouth, clearing in 1 storm of 43.

## Ranking

| Rank | Stretch | Length (km) | Travel at storm flow (h) | Ungauged area entering (km²) | Largest ungauged entries (km², km down) | Storms | Ungauged share of storm water: median (largest storm) | Misplaced: mean along it (worst point) | Arrival shift (h) | Share of the Delta inflow it joins | Storms clearing the bar | Gauged inflows the model spreads or misses: share, shift (h) | Virtual gauge? | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Calaveras: New Hogan to the Delta (into the Delta without it) | 69.1 | 7 | 604 | (unnamed) 261, 60; Indian Creek 72, 21; (unnamed) 55, 1 | 16 | +78% (+65%, Feb 2017) (est.) | 35.1% (78%) | 0.8 | +78% | 16 of 16 | none | **yes** | 78% of the Delta inflow it joins is ungauged water the Delta model never gets: its volume, and the concentration of what it carries, wrong by more than the gauges' 10%; with a third of the estimated water, 55%, still clear |
| 2 | Mokelumne: Camanche to the Delta (into the Delta without it) | 60.9 | 10 | 1045 | Dry Creek 839, 58; (unnamed) 42, 50; Murphy Creek 13, 1 | 16 | +66% (+68%, Feb 2017) (est.) | 8.5% (66%) | 0.2 | +66% | 16 of 16 | none | **yes** | 66% of the Delta inflow it joins is ungauged water the Delta model never gets: its volume, and the concentration of what it carries, wrong by more than the gauges' 10%; with a third of the estimated water, 40%, still clear |
| 3 | Cosumnes: McConnell to the Delta (into the Delta without it) | 16.3 | 3 | 561 | (unnamed) 397, 10; Badger Creek 100, 4; (unnamed) 19, 10 | 43 | +39% (+61%, Oct 2021) (est.) | 17.6% (39%) | 0.1 | +39% | 41 of 43 | none | **yes** | 39% of the Delta inflow it joins is ungauged water the Delta model never gets: its volume, and the concentration of what it carries, wrong by more than the gauges' 10%; with a third of the estimated water, 18%, still clear |
| 4 | Putah Creek: Diversion Dam to the Yolo Bypass (into the Delta without it) | 41.4 | 7 | 186 | Dry Creek 133, 4; McCune Creek 15, 1 | 20 | +89% (+98%, Oct 2021) (est.) | 74.4% (89%) | 2.1 | +25% | 18 of 20 | none | **yes** | 25% of the Delta inflow it joins is ungauged water the Delta model never gets: its volume, and the concentration of what it carries, wrong by more than the gauges' 10%; with a third of the estimated water, 10%, still clear; in the reach, arrival shift 2.1 h against 1.0 h |
| 5 | American: Nimbus (Fair Oaks) to the Sacramento (water held further down) | 36.3 | 9 | 661 | (unnamed) 503, 30; Chicken Ranch Slough 37, 28; (unnamed) 32, 4 | 43 | +30% (+81%, Oct 2021) (est.) | 7.9% (30%) | 0.4 | held by a gauge | 1 of 43 | none | **no** | misplaced water 8% of the flow on average along it, within the gauges' own 10% |
| 6 | Sacramento: Colusa to Wilkins Slough | 40.5 | 7 | 2043 | Butte Creek 2033, 8 | 13 | -58% (-66%, Mar 2019) | 19.5% (46%) | 0.4 | held by a gauge | 0 of 13 | none | **no** | the stretch loses water in storms (-58%): spills, overbank flow and diversions, which a virtual inflow cannot give back |
| 7 | Sacramento: Wilkins Slough to Verona | 63.4 | 8 | 7768 | Colusa Basin Drainage Canal 4036, 46; Feather River 2437, 62; (unnamed) 899, 63 | 7 | -9% (-9%, Jan 2017) | 6.1% (13%) | 0.2 | held by a gauge | 0 of 7 | +71%, 0.9 | **no** | misplaced water 6% of the flow on average along it, within the gauges' own 10% |
| 8 | Feather: Boyd's Landing to the Sacramento (water held further down) | 34.2 | 3 | 1683 | (unnamed) 892, 23; Bear River 749, 15 | 16 | +18% (+35%, Dec 2022) (est.) | 7.8% (18%) | 0.2 | held by a gauge | 0 of 16 | +9%, 0.1 | **no** | misplaced water 8% of the flow on average along it, within the gauges' own 10% |
| 9 | Cosumnes: Michigan Bar to McConnell | 39.6 | 9 | 491 | Deer Creek 331, 39; (unnamed) 41, 26; Arkansas Creek 34, 7 | 3 | -13% (-60%, Feb 2025) | 4.1% (9%) | 0.1 | held by a gauge | 0 of 3 | none | **no** | the stretch loses water in storms (-13%): spills, overbank flow and diversions, which a virtual inflow cannot give back |
| 10 | Sacramento: Bend Bridge to Colusa | 187.3 | 22 | 7708 | (unnamed) 2079, 117; Thomes Creek 762, 58; (unnamed) 550, 110 | 13 | +11% (-12%, Mar 2019) | 2.1% (7%) | 0.1 | held by a gauge | 0 of 13 | +5%, 0.1 | **no** | misplaced water 2% of the flow on average along it, within the gauges' own 10% |
| 11 | Bear: below Camp Far West (Wheatland) to the Feather (water held further down) | 19.2 | 3 | 748 | (unnamed) 341, 14; Dry Creek 297, 11; Yankee Slough 97, 14 | 17 | +46% (+55%, Dec 2022) (est.) | 15.0% (46%) | 0.1 | held by a gauge | 0 of 17 | none | **no** | arrival shift 0.1 h, within 1.0 h (the gauges' own 0.1 h, or the hour) |
| 12 | Cache Creek: Clear Lake to Rumsey | 53.4 | 6 | 813 | North Fork Cache Creek 266, 13; Bear Creek 266, 40; (unnamed) 50, 32 | 11 | +44% (+21%, Feb 2019) | 3.5% (9%) | 0.1 | held by a gauge | 0 of 11 | 0%, 0.0 | **no** | misplaced water 4% of the flow on average along it, within the gauges' own 10% |
| 13 | San Joaquin: Newman to Crows Landing | 17.4 | 5 | 3866 | Merced River 3288, 2; Orestimba Creek 465, 16; (unnamed) 44, 12 | 3 | +21% (+21%, Mar 2023) | 6.4% (16%) | 0.1 | held by a gauge | 0 of 3 | none | **no** | misplaced water 6% of the flow on average along it, within the gauges' own 10% |
| 14 | Merced: Snelling to Stevinson | 65.7 | 16 | 493 | (unnamed) 281, 24; (unnamed) 45, 18; Jones Drain 27, 29 | 3 | +7% (+7%, Mar 2023) | 1.2% (3%) | 0.1 | held by a gauge | 0 of 3 | none | **no** | misplaced water 1% of the flow on average along it, within the gauges' own 10% |
| 15 | Feather: Gridley to Boyd's Landing | 49.7 | 3 | 788 | (unnamed) 531, 12; Jack Slough 137, 36; (unnamed) 19, 48 | 5 | +11% (+12%, Jan 2017) | 1.8% (5%) | 0.0 | held by a gauge | 0 of 5 | +33%, 0.3 | **no** | misplaced water 2% of the flow on average along it, within the gauges' own 10% |
| 16 | Sacramento: Verona to Freeport | 52.9 | 7 | 2016 | (unnamed) 899, 0; (unnamed) 698, 31; (unnamed) 62, 35 | 9 | -5% (+8%, Feb 2017) | 0.9% (2%) | 0.0 | held by a gauge | 0 of 9 | +24%, 0.2 | **no** | misplaced water 1% of the flow on average along it, within the gauges' own 10% |
| 17 | Yuba: Englebright to Marysville | 27.8 | 2 | 580 | Dry Creek 280, 16; Deer Creek 232, 1; (unnamed) 13, 8 | 19 | +18% (+15%, Jan 2017) | 2.9% (7%) | 0.0 | held by a gauge | 0 of 19 | none | **no** | misplaced water 3% of the flow on average along it, within the gauges' own 10% |
| 18 | Sacramento: Keswick to Bend Bridge | 65.2 | 6 | 1281 | Bear Creek 326, 38; Stillwater Creek 173, 33; Churn Creek 98, 27 | 14 | +11% (+7%, Feb 2017) | 1.3% (3%) | 0.0 | held by a gauge | 0 of 14 | +39%, 0.2 | **no** | misplaced water 1% of the flow on average along it, within the gauges' own 10% |
| 19 | Stanislaus: Orange Blossom Bridge to Ripon | 66.7 | 11 | 240 | Wildcat Creek 40, 8; (unnamed) 9, 20; (unnamed) 7, 22 | 3 | +4% (+2%, May 2017) | 0.4% (1%) | 0.0 | held by a gauge | 0 of 3 | none | **no** | misplaced water 0% of the flow on average along it, within the gauges' own 10% |
| 20 | Cache Creek: Rumsey to Yolo | 61.7 | 8 | 441 | (unnamed) 104, 54; (unnamed) 58, 31; (unnamed) 33, 23 | 15 | +10% (+16%, Feb 2019) | 0.4% (1%) | 0.0 | held by a gauge | 0 of 15 | none | **no** | misplaced water 0% of the flow on average along it, within the gauges' own 10% |
| 21 | San Joaquin: Crows Landing to Vernalis | 59.9 | 13 | 1849 | Stanislaus River 319, 57; (unnamed) 285, 11; (unnamed) 279, 28 | 2 | -5% (0%, Feb 2017) | 0.3% (1%) | 0.0 | held by a gauge | 0 of 2 | +38%, 0.3 | **no** | misplaced water 0% of the flow on average along it, within the gauges' own 10% |
| 22 | Feather: Thermalito to Gridley | 11.3 | 1 | 28 | (unnamed) 6, 6 | 7 | 0% (-15%, Mar 2017) | 1.1% (3%) | 0.0 | held by a gauge | 0 of 7 | none | **no** | misplaced water 1% of the flow on average along it, within the gauges' own 10% |
| 23 | Tuolumne: La Grange to Modesto | 58.1 | 11 | 236 | (unnamed) 61, 11; (unnamed) 19, 12; (unnamed) 16, 19 | 7 | +3% (+3%, Feb 2017) | 0.3% (1%) | 0.0 | held by a gauge | 0 of 7 | none | **no** | misplaced water 0% of the flow on average along it, within the gauges' own 10% |
| 24 | San Joaquin: above the Merced to Newman | 0.4 | 0 | 0 | none over 5 km² | 0 | no record | no record | no record | no record | no record | no record | **no** | no storm with every gauge reporting |
| 25 | Yolo Bypass: Woodland to Lisbon (into the Delta without it) | 24.0 | 2 | 0 | none over 5 km² | 6 | 0% (0%, Feb 2017) (est.) | 0.0% (0%) | 0.0 | 0% | 0 of 6 | +7%, 0.0 | **no** | ungauged water 0% of the storm's, 0% of the Delta inflow it joins: within the gauges' own 10% |

## The size at which a catchment's storm water reaches the gauges' accuracy

For each stretch that clears: its median storm runoff per km² of ungauged land, the median storm flow of what it joins (the Delta inflow for water lost, else the stretch's foot), and the catchment area whose storm water alone is 10% of that.

| Stretch | Storm runoff (L/s per km²) | Flow it joins in storms (m³/s) | Area for 10% (km²) |
| --- | --- | --- | --- |
| Calaveras: New Hogan to the Delta | 96 | 70 | 73 |
| Mokelumne: Camanche to the Delta | 96 | 137 | 142 |
| Cosumnes: McConnell to the Delta | 55 | 99 | 180 |
| Putah Creek: Diversion Dam to the Yolo Bypass | 67 | 63 | 94 |

## Reading the rest of the list

- **Stretches that lose water in storms.** The Sacramento from Colusa to Wilkins Slough loses, in the median storm, water equal to 58% of what reaches Wilkins Slough, and from Bend Bridge to Colusa it loses in some storms and gains in others. The Cosumnes from Michigan Bar to McConnell lost water in 2 of the 3 storms McConnell has reported (from March 2024). This is water leaving the river over its weirs and banks into the flood basins and floodplains. A virtual inflow cannot give it back; it is a question of flood spill, not of ungauged inflow.
- **The Yolo Bypass from Woodland to Lisbon.** Its gauged inflows that the Delta model does not read, the Sacramento Weir's spill (USGS 11426000) and Putah Creek, are 7% of Woodland's storm water, under the bar. Its own ungauged land, Willow Slough's among it, cannot be measured from NHDPlus V2, which does not follow the bypass (#15), so it is not tested here.
- **The San Joaquin from above the Merced to Newman** is 0.4 km long, a tenth of an hour: nothing to place, whatever its record.
- **Gauged tributaries the blend spreads.** The model's tributary gauges place temperature and geometry, not flow, so the blend spreads them as it does ungauged water. The largest is the Feather between Wilkins Slough and Verona, 71% of Verona's storm water, shifting an arrival by 0.9 hours: just under the hour. The others (Keswick to Bend Bridge 39%, Crows Landing to Vernalis 38%, Gridley to Boyd's Landing 33%, Verona to Freeport 24%) shift it by 0.3 hours or less. None clears, but the mechanism a virtual gauge needs would place them too, at no cost in estimates.

## The size threshold

From the table above: at the storm runoff of each clearing stretch's ungauged land, a catchment's storm water alone is 10% of the flow it joins from about 70 km² (the Calaveras, whose New Hogan release in storms is small) to 180 km² (the Cosumnes). **Recommended: a virtual gauge for every ungauged catchment of 100 km² or more whose water would otherwise never reach a gauge: one entering below the last gauge of a reach that runs into the Delta.** Everywhere else the gauges already hold the water, and this test says the blend places it well enough. As a share rule, which carries to other regions: a catchment whose median storm water is over the gauges' 10% of the flow it joins, and which no gauge downstream measures.

The catchments that rule takes, from NHDPlus:

| Reach | Catchment | Area (km²) | Where |
| --- | --- | --- | --- |
| Mokelumne | Dry Creek | 839 | joins 57.5 km below Camanche, near Thornton. USGS gauges it again near Galt (11329500) since June 2025 |
| Calaveras | unnamed in NHDPlus | 261 | joins 60 km below New Hogan, near Stockton |
| Cosumnes | unnamed in NHDPlus | 397 | joins 10 km below McConnell |
| Cosumnes | Badger Creek | 100 | joins 4 km below McConnell |
| Putah Creek | Dry Creek | 133 | joins 4 km below the Putah Diversion Dam |

The Calaveras's Indian Creek (72 km²) and the rest of each reach's smaller land stay unplaced, as the issue asks.

## The next build step (wave 3, not built here)

1. **Real gauges first, where there are any.** Dry Creek near Galt is gauged again: add it as a gauged inflow to the Mokelumne where it joins. The Cosumnes's reach already reads McConnell; the Delta model should take McConnell, not Michigan Bar. Neither needs an estimate.
2. **A point inflow in a river-routing reach.** Today a reach's flow comes only from its main gauges (`fdmr_plugins.river_routing.model.build`), and the Delta model reads its boundary flows from the release gauges directly (`dsm2.toml`). The step: a reach adds an inflow (gauged, or a virtual gauge's estimate, labelled as one) at its join, carries it below, and hands its own flow at the mouth to the Delta model's boundary instead of the release gauge. The gauged tributaries the blend spreads can use the same mechanism.
3. **Then the virtual gauges** for the catchments in the table above, with the runoff estimate the issue describes. Dry Creek near Galt, now gauged, is the held-out test catchment for it.

## Limits

- The four yeses rest on estimates: the Cosumnes at Michigan Bar's runoff per km² stands in for the east-side foothills, and Arcade Creek's (mostly urban) for the valley floor, an upper bound there. Woodbridge, the Mokelumne's only gauge below Camanche, measures just the first 104 km² of the 1,045, too little to scale from. Each yes still clears with a third of the estimated water, Putah's only just.
- Daily values. On stretches shorter than a day of travel the daily gain holds some timing noise; the storm totals that the shares use do not.
- The Delta's own islands and the creeks entering the Delta directly (Marsh Creek, French Camp Slough, Morrison Creek) are not stretches between gauges and are not tested.
