# Storm inflow between gauges: are virtual gauges false precision? (#116)

Issue #116 would add virtual gauges where ungauged creeks and runoff enter a river or the Delta. Its first step, set by the owner, asks whether that is false precision, stretch by stretch: a virtual gauge goes only where the water the model misplaces, times how long it is misplaced, clears what the gauges' own accuracy allows. `rank.py` measures every stretch between real gauges in `regions/sf-bay-delta`, and below each lone release gauge, and ranks them. `stretches.toml` defines the stretches. `results.md` holds the outcome and what follows from it.

```
python -I tools/validation/storm_inflow/rank.py [--cache DIR]
```

prints the ranking and threshold tables that `results.md` holds (its reading of them is written by hand). Runs anywhere with the internet: public data only, standard library only. About 15 minutes the first time, most of it CDEC's hourly records; seconds from the cache after.

## What the model does now

- **Between two main gauges** the flow is a blend of the two records by distance, each shifted by the wave's travel time (`fdmr_plugins.river_routing.model.build`). At a fraction f of the way down, the flow holds f of whatever the stretch gains. The foot gauge's record is matched exactly, so nothing is lost; water that joins near the foot shows up too early and too far up, and water that joins near the top too late.
- **Tributary gauges do not enter the flow**. They place temperature and the reach's geometry (`fdmr_runner.geometry`), but the flow between main gauges is the blend alone. So the blend spreads gauged tributaries the same way as ungauged ones.
- **Below a lone release gauge** the reach carries the release and nothing else. Whatever joins below it is missing for the rest of the reach. Where a main gauge further down measures it (the American's water at Freeport, the Bear's at Verona) it comes back there. Where the reach runs into the Delta it never does: the Delta model takes its boundary flows from `dsm2.toml`, which reads Camanche's release for the Mokelumne, New Hogan's for the Calaveras, Michigan Bar for the Cosumnes and Woodland for the Yolo Bypass.

## The measures, for each stretch

1. **Length and travel time.** L from the reach's geometry. Travel time T = L / (1.5 v): the model's own wave speed (`WAVE_TO_WATER`), with v the water's speed at the stretch's median storm flow, from a power law v = c Qᵇ fitted to USGS's field measurements at the stretch's gauges, all of them on record (ref:usgs_waterdata). Lower Putah Creek has no field measurements, so it takes the region's published channel there (wide-channel uniform flow).
2. **The drainage area entering along it, and where.** From NHDPlus V2 (ref:nhdplus), read through NLDI (ref:nldi) and the USGS GeoServer: the main stem's total drainage area at the foot less the top's and the gauged inflows' (their gauges' drainage areas). Every NHDPlus flowline that ends in the main stem is a joining tributary, with its area and where it joins; the largest ungauged ones are listed.
3. **The ungauged inflow in past storms.** Daily discharge, water years 2017 to 2026 (USGS daily means; CDEC, ref:cdec, hourly or event values averaged to days). A storm is a run of days with the stretch's storm series (its foot gauge, or the estimate below) above its 98th percentile, merged across gaps of up to 3 days and widened by a day before and two after. Over each storm's days, G = D(t) − U(t − T) − Σ J(t − Tⱼ): the foot gauge less the top gauge and the gauged inflows, each shifted by its travel time to the foot. The ungauged share s is G over the storm's water at the foot. Where a stretch has no gauge at its foot, a nearby gauged catchment's runoff per km² gives G, scaled to the ungauged area (`like`: the Cosumnes at Michigan Bar, unregulated, for the east-side foothills; Arcade Creek, mostly urban, for the valley floor, an upper bound there). A real gauge part way down that the model does not read can serve instead (`check`), but the one candidate, the Mokelumne at Woodbridge, measures too little of the land below Camanche to scale from. Those are estimates, marked so, and each yes among them is tested again with a third of the estimated water.

**How much of it is misplaced.** The water really enters where its area does: a(x) of the ungauged area has joined by x. Blended, the model holds f(x) of the gain at x; lone, none of it. The misplaced share at x is |f(x) M − (G a(x) + J(x))| / Q blended, or (G a(x) + J(x)) / Q lone, where M is the whole gain and J(x) the gauged inflows joined by x. w is its mean along the stretch.

**What it changes on the page.** A release crossing the stretch moves at the water's speed, v ~ Qᵇ (b from the same fit, 0.3 to 0.6 here), so a flow wrong by a share w shifts its arrival by about b w T, and its spread with it, since dispersion grows with speed. Where the water never reaches a gauge, the Delta's inflow, and the concentration of anything the release carries into the Delta, are off by its share of the Delta inflow it would join (the Delta model's boundary flow there, which holds none of it).

**The bar.** USGS rates its daily records "good" when about 95% of daily discharges are within 10%, "excellent" within 5% (ref:usgs_wdr1983). With ε = 10%, the gauges themselves shift the arrival by b ε T. A stretch earns a virtual gauge where its ungauged water's arrival shift, in the median storm, is larger than both that and an hour, the owner's figure for a blend that is right anyway. Where the water is lost into the Delta it earns one where its share of the Delta inflow it would join is larger than ε. A stretch that loses water in storms (spills, overbank flow, diversions) is a no for this issue: a virtual inflow cannot give back water that left.

Gauged inflows that the blend spreads, or that a lone reach misses, are shown apart. They need no estimate, only placing where they join.

## Limits

- Daily values. A stretch shorter than a day of travel has its lag interpolated between days, so its daily G holds some timing noise; the storm's whole water, which s uses, does not.
- G holds everything the gauges do not: creeks and runoff, but also diversions, return flows, spills over weirs, and each gauge's own error. A stretch's storms with a negative G lost water.
- Where a stretch's G is an estimate from a neighbour, it is a screening figure: its order of size, not its value, decides.
- The Delta's own islands and the creeks entering the Delta directly (Marsh Creek, French Camp Slough, Morrison Creek) are not stretches between gauges and are not tested here.
