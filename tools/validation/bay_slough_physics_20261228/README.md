# Threemile Slough, Liberty Island and the Delta instruments

The best lead is a part of Liberty Island that exchanges water slowly with the rest of the island. The largest local flow improvement came at Threemile. It also disrupted salt transport elsewhere. The guarded Sturgeon restart remains the local reference. Live forecasts and the public scorecard are unchanged.

The [station tables](matched.md) give the gains and losses. The [reproduction guide](reproduce.md) lists the commands and [receipts](receipts.json) identify the evidence. There are eleven dated experiments in this group. Each decision is in the lab notebook.

## How much of this is a forecast test?

These are six development replays from August 19 through November 19, 2026. Five cover 336 hours with reconstructed boundary conditions. November 19 uses a separate frozen input package and covers 332 hours. Earlier observations inform the restart. Readings after issue are reserved for scoring. Archived earlier observations could have arrived late. We have used these dates in previous studies. They cannot establish performance on a future season.

There are 233 eligible station runs across 43 conductivity stations. Eight stations were kept out of the restart. Five of six starts at Threemile had enough conductivity data. All six had discharge. The [paired results](threemile-scores.json) keep missing scores visible. At each station we calculate root mean square error on common quarter hours. The overall percentage averages paired changes across eligible station runs. Local percentages are medians of paired changes. Counts of wins over holding use only the 231 eligible pairs with a prior reading.

For water changes, we require local improvement and check seven lead intervals. A single supported salt loss above 5%, a drop in wins against holding, or a higher mean or median relative error for all sites or the excluded sites over the full window or week two can block adoption. The four discharge sites also have limits on lost accuracy and timing. These engineering limits are more demanding than what a small difference between noisy sensors could establish scientifically.

## What the river tests taught us

At Threemile the mapped lengths of channels 309 and 310 exceed the hydraulic lengths by about 27% and 15%. Increasing only the friction path cut median discharge RMSE from 220.30 to 174.32 m³/s. All five supported conductivity comparisons improved there. Median reversal error rose from 5.52 to 6.21 minutes. Central Delta salt errors were worse. In the September 3 replay alone, Bacon Island lost 38.55%. Holding wins fell from 96 to 92. Explicit bend losses caused much larger harm, including a 15.11 minute increase in median reversal error. Constriction losses were much smaller but increased overall mean conductivity error by 0.011%.

The [exchange analysis](exchange.json) shows what accompanied the largest flow improvement. Median net water volume at Threemile changed from −96.2 to −82.7 million m³ per run along the signed channel axis. Bacon Island's signed median barely changed. Nearly all of its added squared conductivity error came from changes in the 25-hour mean. The necessary next measurement is the salt carried into and out of the intervening junctions on each tide. Conductivity is a salt indicator. Discharge times conductivity at a point is insufficient to identify an actual salt source.

## Why keep the Liberty Island result?

The [CDFW management plan](https://www.nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=102437&inline=#page=58) describes several tidal connections and a wide range of residence times. The frozen model has one opening. With 128,492 terrain cells and the original outer floodplain, 128,488 cells have a connected path through the mapped terrain. Minimum sill height changes when they flood. A wave travel calculation estimates the in-phase fraction only. It cannot route a delayed wave. All three curves preserve the initial inventory with an effective deep volume. The initial attempt to stretch the surveyed deep curve was discarded. No artificial bottom is presented as a survey. [Storage checks](storage-screen.json) document the six initial states.

A different test kept the original water solution and partitioned 1.679 million m³ of mapped northern low-water inventory from the main basin. Both parts start with the same concentration. The slow scenario exchanges a volume equivalent to this pocket every 25 days. Other scenarios use five days or the tidal volume displaced each step. These scenarios test the role of incomplete mixing. A residence time is not a measured coefficient of exchange.

The three area changes reduced simulated median gross exchange by 1.16%, 1.24% and 1.76% respectively. None improved more than three starts at Cache Slough.

The slow case improved five of six Cache Slough starts. Median whole-run error fell 0.52% and second-week error fell 0.67%. The October 3 trial lost 0.45%. Across 233 pairs mean error fell 0.0093%. On the 48 excluded pairs it rose 0.00016%. This small difference failed the predeclared rule and has no demonstrated physical significance. The faster case had a smaller benefit. The displacement alternative won only once. Independent velocities and water levels at the actual openings would help distinguish mixing from an incorrect connection.

## What the instruments allow us to say

The [field register](field_position_notes.md) records source coordinates and two possible mounts. Site coordinates can be bank references. Current terrain and a reach-average stage reconstructed from water volume can each differ from conditions at the sensor. The low-water proxy is the mean of six complete pre-issue 24.84-hour minima. At the existing Emmaton position the two mounts sample the same model layer at every step. A linear within-layer profile did not improve the result. At the alternative position only 107 of 8,048 times could support a float one metre down. None supported the fixed mount. The apparent 0.10% benefit of a depth-averaged bank sample repeats earlier evidence and does not identify the instrument.

The paired [sensor stress tests](uncertainty.json) change observations for diagnostics only. The flow gain from the mapped path survived every clock and magnitude shift. Of 28 full-run conductivity losses over 5%, 25 survived every perturbation, including removal of the most influential reading. These scenarios cannot exclude fouling, common bias, site moves, rating changes or correlated outages. They do not estimate a probability of hardware failure.

## Where DSM2 was comparable

On the three overlapping historical starts the guarded control beat archived raw DSM2 QUAL on 14 of 21 nominally aligned station runs. The same count held separately for days one through five and week two. Compare those figures with 11 of 21 against holding across the full 14 days. Emmaton is a separate three-way win over the archived endpoint, where the sampling position differs. There are no corresponding QUAL records here for Threemile, Liberty Island or Rio Vista. The [exact pairs](qual-pairs.json) keep every eligibility count.

The raw QUAL run started from zero in August. Sturgeon uses earlier observations elsewhere. Shared forcing and matching clock masks cannot eliminate that advantage or reconcile section concentrations with moving water parcels. The tests answer which historical output was closer at the listed points. They cannot rank operational forecast systems.

The travel-time curve changed the 14-day QUAL count from 14 to 15 wins out of 21. The extra win was Port Chicago on October 3, by 0.16 µS/cm against an RMSE of 2,864. This narrow change in rank came with worse overall accuracy.

## Quality checks

The study uses the same six issue states and observations as the [earlier study](../bay_tidal_reach_20261228/README.md). Replaying the unmodified state with extra sampling reproduced every reference prediction exactly. The broad regression run covered 696 project tests on the research guest. The 12 dedicated tests also passed. Across the 72 hydraulic, residence and sampling replays the maximum relative tracer residual stayed below 6.81 × 10⁻⁸. No issued model data, protected validation period, deployment or website was changed.
