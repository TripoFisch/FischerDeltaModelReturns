# The Green–Duwamish field comparison

The field evidence comes from the same 1965 experiments described in the [1966 thesis](https://thesis.caltech.edu/9180/) and the [1968 USGS report](https://doi.org/10.3133/pp582A). The latter used a different integration and horizontal mixing assumption. Comparing the papers does not create another observation.

## Measured versus represented

[USGS Professional Paper 582-A, p. A18](https://pubs.usgs.gov/pp/0582a/report.pdf#page=24) describes eight dye stations at Renton. The lateral numbers are in feet from an arbitrary datum. Station 135 is **not** a distance of 135 feet from one waterline. The cross-section diagram appears as Figure 14 there. The comparable diagram is Figure 61 on thesis PDF p. 187. The thesis author states the integration span of 62.5 to 135 feet on p. 189. Our [reading of the diagram](fc_trace.py) estimates four local-depth velocity samples at each lateral station, using the published contour field to approximate the velocity distribution.

A previous C120 experiment used a 165 ft proxy section and a uniform transverse coefficient of 0.133 ft²/s. Its longitudinal estimate of 39.2 ft²/s is reproducible. The early proxy is a different geometry. Using a common quadrature to separate shape and exchange gives the [following results](section.json).

|Section|Area, ft²|Mean speed, ft/s|Flow, ft³/s|Constant mixing K, ft²/s|Local mixing K, ft²/s|
|---|---:|---:|---:|---:|---:|
|C120 proxy|552.5|0.561|310|39.2|43.7|
|Diagram estimate|338.7|0.931|315.4|124.7|101.5|
|Diagram at the same flow as C120|338.7|0.915|310|120.5|98.0|

The 310 ft³/s value is an approximate Renton discharge from the August 3 low-flow relationship. The velocity survey was on August 31 under similar conditions. Neither comparison establishes the exact discharge during that measurement. Changing the geometry helps explain the older mismatch. Simply replacing the width is insufficient.

The two longitudinal experiments give **70–90 ft²/s**. An estimate from the lateral concentration pattern during the falling limb on August 31 is about **75 ft²/s** in the thesis. The author's resolved estimate in the thesis is 84. [The later integration](https://pubs.usgs.gov/pp/0582a/report.pdf#page=28) gives 88. These last two are predictions.

The [fresh comparison](renton.json) gives 66.7 for the river shortcut, 70.6 for parabolic shear with Deng mixing, 93.0 for the ideal power profile and 101.5 for the traced integration. With separate and joint 10% changes in velocity contrast, shear and depth, the traced result spans 67.9–151.6. The native parabolic method is within the longitudinal range for 18 of 27 scenarios against six for the traced result. These are input scenarios, not probabilities. A traced profile is not an automatic upgrade.

## Clocks, coordinates and old experiments

|Check|Primary evidence|Earlier model assumption|
|---|---|---|
|3 August 1965 upstream release|[USGS p. A6](https://pubs.usgs.gov/pp/0582a/report.pdf#page=12) and thesis p. 174 give 09:30 at Orillia Bridge.|A nominal 08:00 start appears in C131 and C139.|
|Passage at Renton|[USGS p. A12](https://pubs.usgs.gov/pp/0582a/report.pdf#page=18) reports mean passage about 12:04:30.|A modeled input peaks about 10:48 in C120. C131 and the center of the C139 release distribution use about 08:51, 39 minutes before the upstream injection. Peak and mean are different quantities.|
|Renton to Cherry Street|Table 29 on thesis PDF p. 161 gives stations 69,270 and 53,640 ft. Their separation is 4,764.024 m.|C131 uses the 15,630 ft separation. C139 uses 13,200 m.|
|Tidal reversal|Thesis p. 176 places the 18:10 reversal at 42nd Street. The cloud returned beyond Cherry Street and later passed it downstream again.|A reversal imposed across the full reach cannot establish simultaneous arrival at each section.|

These are printed study clocks without a modern UTC conversion. The documented mismatch matters even if the trial reproduces a triple crossing. Treat the older calculations as mechanism demonstrations for this purpose. Neither their code nor their archived results were changed. Exact reference file hashes are in [the first receipt](pre.json).

For the field placement check, at approximately 12:15 on August 31 the reported center and bank readings were 110 and 40 parts per billion. At 13:00 they were 25 at the center and 60 at the right bank (thesis p. 186). Sampling across the section took about two minutes. The longitudinal tests had only one concentration point per section and some records at 42nd Street and Boeing Bridge experienced a possible scale problem. Keep calibration, placement and temporal aliasing separate.

