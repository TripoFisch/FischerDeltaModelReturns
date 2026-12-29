# Where did the implausibly fast Eastern Scheldt current come from?

One opening only 40 m wide carried all of the calculated changes in a 7.14 km² shallow area. On the real survey the surrounding flat touches seven neighbouring areas at mean water. The model's other paths were missing.

![Assigned water and simulated velocity peaks on the survey](shore.png)

We let those paths fill when their surveyed crests were covered, and allowed finite time for surrounding water to respond. This reduced the 100 m model's maximum internal speed from **10.29 to 2.05 m/s** during a separate October 2022 tide. All three interior gauges improved. Their mean water-level error fell from **11.96 to 10.48 cm**. The simulated speed is unverified by current measurements.

**The storm check failed.** During Storm Pia the computed peak changed by 32% when we halved the time step. The error in water level was about 31 cm overall, and much larger in the closure interval. Other choices of storage and pressure made some errors worse. Keep the experiment for study and leave the operational model unchanged.

## Evidence

- [Survey, unresolved channels and water balance](physics.md)
- [All eight development results at both resolutions and all three gauges](development.md)
- [A different October tide, incomplete spring and Storm Pia time-step test](transfer.md)
- [Reproduction guide](reproduce.md), [source identities](sources.json), [independent numerical checks](checks.txt)

The exterior level at Roompot Buiten drives these reconstructions at every time. The recorded levels inside the barrier supply the score. This separates uncertainty inside the estuary from errors in predicting a future surge at sea. Measured exterior levels would be unknown in an issued 14-day forecast.

## Registered experiments

- [Where does the extreme velocity arise in the Eastern Scheldt?](inlet-jets-plan.md)
- [Which real shallow-water paths did the deep-channel approximation lose?](inlet-flats-plan.md)
- [Can permanently submerged secondary channels prevent the local jet?](inlet-submerged-plan.md)
- [Does a finite filling time stop a shallow flat borrowing water instantly?](inlet-lag-plan.md)
- [Can surveyed shared banks distribute the pressure load across real shallow paths?](inlet-lateral-plan.md)
- [Can shallow water cross the mapped flats as the tide rises?](inlet-overspill-plan.md)
- [Does water lose energy when it leaves a surveyed constriction?](inlet-throats-plan.md)
- [Can a shallow crossing stay dry at the lower table boundary?](inlet-drylimit-plan.md)
- [Do shallow crossings and finite filling time need each other?](inlet-coupled-plan.md)
- [Will the combined shallow-water treatment survive a different tide?](inlet-repeat-plan.md)
