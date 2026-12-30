# Can separate deep and shallow beds reduce the false sediment pulse at Holland Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-shelf-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Separating deposits in shallow and deep water reduced simulated sediment error at Holland Cut by 26 to 30 percent. Two other gauges missed the safeguards. How much of the shallow edge belongs to the surrounding pool made a large difference.

## Question

Does the current reach too much of the sediment that settles in shallower water?

## Method

Take 10 m terrain samples from the mapped sides of Franks Tract. Break each of 20 existing cells into shallower and deeper sections relative to the nominal floor of the flooded tract. Keep the original total water volume, sediment, channel flow and forcing.

Assign more of the current to the deeper section. Compare putting both bed supplies in reach of the same current with keeping deposits separately. Test settling at each local depth as a distinct alternative. Check the split at a second terrain elevation and after omitting samples closer to a point representing the pool than to the channel.

Independently calculate the widths and cross sections as the water level changes through the model's own section tables. Repeat the separate bed test with each settling method. Finally, compare the two sites separately to measure how they interact.

## Measured

Use the three open replays starting October 18, November 2 and November 19, 2026 and 17,745 optical readings at five CDEC stations. Compare whole-period and week-by-week mean absolute and root mean square errors. Isolate variations around successive 25-hour means using 3,682 paired quarter-hours at Holland Cut.

The main change must lower both full-period errors and the squared error of short variations at Holland on all three starts. The direction must hold under both geometry checks. Both five-site errors must improve overall and in both weeks with no gauge losing more than one percent on either full-period error.

## Results

The estimated shallow part of channel 121 covered 36 percent of the bed but carried only 10 percent of the flow. On 264 those shares were 58 and 24 percent. Just changing the stress while allowing both parts of the current to reach all the deposits made little difference.

Separate bed supplies reduced Holland Cut's root mean square error from 1.80, 3.77 and 3.12 to 1.30, 2.79 and 2.18 mg/L. The model still lagged the weak measured tidal signal by 160 to 251 minutes. Holding the latest reading did better at 0.56, 0.82 and 0.51.

Mean absolute error across all five sites fell from 3.502 to 3.312 mg/L. Both measures improved in each week. On November 2, however, Rio Vista's mean absolute error increased 1.068 percent. Old River's root mean square error rose 1.159 percent even as its mean absolute error fell.

Omitting samples nearer a pool point passed the numerical checks. Holland's errors fell by 11.1, 11.7 and 9.2 percent. The largest loss elsewhere was 0.56 percent. But the estimated shallow area on 121 fell from 36 to 8 percent. The location of that boundary is uncertain.

Splitting only one branch at a time passed the numerical checks for both branches. About 71 percent of the combined reduction in short-period squared error came from channel 121. Independent estimates from changing water levels also improved Holland, but suggested almost no net storage on 264, where the terrain estimate suggested 69 to 125 tonnes.

## Physics

Keeping shallow deposits out of the deeper current reduced the simulated sediment pulse. The amount retained on each side depends strongly on the geometry. The field readings alone cannot tell us which split is physically right.

## Prediction

The primary case missed two station safeguards. One planned geometry check and both exploratory single-branch tests passed the error comparisons. All still lost to holding Holland's latest observation.

## Decision

Keep the original settings. Give priority to the boundary between channel 121 and Franks Tract. Check the shallow bed and flow across the edge independently, then evaluate one rule on a new period before extending it.

## Limitations

Turbidity is a measurement of water clarity. The estimated concentrations depend on the local optical relation and grain mix. A reading at one depth may differ from a cross-section average. No direct samples establish the stored mass or the current at the bed.

The new sections determine stress and access to deposited sediment. They share the original transport calculation and remix suspended material every five minutes. The calculation omits wave erosion and longer exchange times between shallow and deep water. A point representing the pool cannot establish the true boundary.

The water and forcing are historical reconstructions. These dates also informed the earlier study. Two periods cover 14 days and the last covers 332 hours. Old River has no first period and limited observations in the second.

## Reproduction

Run the geometry, replay and paired score scripts in the study guide. Verify the equal-depth control against the complete original channel arrays and run the nine synthetic checks.

New runs of the October pool exclusion, November 2 main trial and November 19 moving-section trial reproduced their concentration arrays, signed transfers and mass accounts exactly.

## Record history

- 2026-12-30 · Registered the geometry, alternatives, accounting checks and scoring rule before extracting new profiles or running the tests.
- 2026-12-30 · After checking the depth classes and stage range, registered an independent calculation using the solver's changing widths.
- 2026-12-30 · After the first two dates showed sensitivity near Franks Tract, registered separate-location tests before inspecting the last date's main result.
- 2026-12-30 · Completed 30 replays. The three equal-depth controls matched the earlier channel arrays. The largest relative sediment imbalance was under four parts per billion. No model setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-shelf-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-shelf-20261230.json)
