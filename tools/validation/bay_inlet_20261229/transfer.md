# Another tide and a shorter time step

**The ordinary-tide gain carried over. The storm peak did not converge.** The [registered comparison](inlet-repeat-plan.md) held the combined method fixed and changed only the historical interval or the numerical step. The [frozen inputs](repeat.sha256) include the original passive filling time and the surveyed overflow treatment. Nothing here calibrates the opening against the follow-up gauges.

## October 2022

The replay starts 1 October 00:00 UTC. After two days of spin-up it scores the next 14 days up to and including 17 October 00:00 UTC. There are [2,017 common 10-minute timestamps](repeat-support.json) with usable exterior and three target records. The stricter panel, which requires code 00 at both the exterior station and each target, retains at least 99.65% per pair. The observation history had been used in another study, so this checks transfer from the development periods into a known historical event.

The score columns give water-level RMS errors in centimetres. The mean is the average of the three site errors, including each gauge once. The final columns use the same calendar and quote the mean of the three separate seven-day errors.

| Method | Grid, m | Roompot inside | Stavenisse | Marollegat | Mean | Both 00 | First week | Second week |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Instantaneous](repeat-instant-200.json) | 200 | 12.706 | 11.301 | 14.205 | 12.738 | 12.725 | 12.236 | 13.212 |
| [Joint](repeat-crosslag-200.json) | 200 | 11.154 | 9.967 | 12.974 | 11.365 | 11.351 | 11.041 | 11.672 |
| [Instantaneous](repeat-instant-100.json) | 100 | 12.210 | 10.585 | 13.088 | 11.961 | 11.948 | 11.532 | 12.366 |
| [Joint](repeat-crosslag-100.json) | 100 | 10.694 | 9.184 | 11.562 | 10.480 | 10.466 | 10.223 | 10.720 |

On both grids each individual station improved under both screens. At 100 m the gain in mean error was 1.48 cm, or 12.4%. Omitting each day in turn left a gain between 1.46 and 1.54 cm. On the 200 m grid the omission gains ranged from 1.35 to 1.43 cm. These checks overlap. They cannot substitute for a second season.

The [same clocks in an earlier network study](../bay_scheldt_20261229/README.md) gave 54.68 cm for the original Sturgeon network, 15.25 cm for the survey-based branches and physical opening and **6.95 cm for an alternative historical effective opening**. That empirical opening beat the new joint method. It does not have the same geometric interpretation. None of these is a test against an issued forecast from another model. The [original April 2021 transfer](../bay_scheldt_20261229/decision.json) remains unscored because Marollegat lacked usable field observations.

Simulated internal speed on the 100 m grid fell from 10.29 to 2.05 m/s. At 200 m it fell from 5.37 to 2.04 m/s. Mean tidal exchange decreased by 1.46% and 1.74% respectively. All October checks passed. Keep the distinction between simulated channel velocities and the measured stages at the three gauges.

## Storm Pia

| Grid | Step | Scored peak, m/s | Level RMS, cm | Mean exchange, million m³ | First closed, UTC 21 Dec 2023 |
|---|---:|---:|---:|---:|---|
| [200 m](crosslag-pia-200.json) | 300 s | 2.615 | 31.267 | 678.391 | 19:20:00 |
| [200 m](refine-pia-200.json) | 150 s | 2.740 | 30.993 | 678.025 | 19:17:30 |
| [100 m](crosslag-pia-100.json) | 300 s | 2.980 | 31.600 | 676.376 | 19:20:00 |
| [100 m](refine-pia-100.json) | 150 s | 3.941 | 31.328 | 676.044 | 19:17:30 |

At 100 m the same internal face, number 19,949, peaked near the simulated closure on both clocks. The time of its maximum moved from 19:30 to 19:25. Its acceleration head changed in magnitude from 0.021 to 0.098 m. The [peak increased by 32.2%](repeat-evidence.json), beyond the 20% allowance. At the shorter step the peaks on the two grids disagreed by 43.8%. The exchange, timing and station changes individually passed the prescribed bounds. At 100 m, mean station error in the inherited closed-gate subset still reached 87.0 cm at the shorter step.

A sensible follow-up would represent the finite motion of the barrier and compare independent gate records before drawing any inference about the peak speed. An instantaneous closure is a strong forcing, and this test alone cannot tell whether it explains the failure.
