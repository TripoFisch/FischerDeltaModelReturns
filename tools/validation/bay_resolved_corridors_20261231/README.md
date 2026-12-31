# What disappears when the Bay grid gets smaller?

**Fast water in the channel and slower water on the flats are being averaged together.** At seven San Pablo cross sections the issued grid carried about 0.48 m/s through the deep core, compared with 0.52 m/s on the original grid. Outside the channel in water 1.6–4 m deep, it carried 0.22 m/s compared with 0.18 m/s. Retaining the flow across each original face before combining cells reproduced both speeds within 0.002 m/s.

This answers a numerical question. **We still need independent current readings to say which forecast is closer to the Bay.** The test uses NOAA's original SFBOFS fields and the corresponding issued Sturgeon forecast. NOAA is the source of the water field in this comparison. The result measures information lost in the transfer. It gives no win or loss against measured water, salt, temperature or fish movement.

## What the test covered

The [frozen issue](corridor_inputs.json) was stamped 04:45 UTC on 31 December 2026 and became available at 06:37:35. Its 14 matching original profiles run from 07:00 through 20:00 UTC. We compared all 13 one-hour intervals. Four of the profiles had matching temperature and salt fields. No gauge observations, later forecasts or withheld trials entered the comparisons. The [Golden Gate experiment](../gate_resolved_faces_20261231/README.md) documents the source and its checksums.

The [existing survey](../bay_strait_20261229/survey.md) defines seven sections through San Pablo Bay and 28 more through Carquinez Strait, Port Chicago and toward Chipps Island. Six sections farther west provide a separate check. One reaches the edge of its survey window and seven cross a route with a documented gap. We withheld those eight. The 41 remaining sections compare only water present on both grids. The earlier survey sampled every 10 m across the route. The original atlas was unavailable here, so we could check widths and areas against its recorded totals, without assuming where either bank fell.

## Does the channel move the right amount of water?

At each cut we measured the difference from the original forecast's signed water transfer. Smaller numbers mean a closer match. These are root mean square differences in cubic metres per second. The middle column keeps the issued velocities and substitutes only the source depth.

| Matched section | Issued grid | Source depth only | Keep the original face transfers and limit speed |
| --- | ---: | ---: | ---: |
| All seven San Pablo sections | 2,523 | 2,431 | 55 |
| San Pablo at most 1.6 m deep | 93 | 94 | 3 |
| Between 1.6 and 4 m | 571 | 570 | 9 |
| At least 4 m deep | 2,108 | 1,958 | 53 |
| Core at least 10 m deep | 1,718 | 1,448 | 53 |
| Four eastern reaches, 28 sections | 2,354 | 2,313 | 68 |

The core is part of the channel. The rows cannot be added. Across San Pablo, the sum of widths on the retained grid was within 0.1% of the survey total and the sum of areas was 2.9% higher. Local bank and depth errors remain possible even when regional totals agree. [Survey checks](route_geometry.json) and [current comparisons](route_sections.json) include each supported cut.

## Does the water stay in the right cells?

We compared the change in water stored in each cell with flow across its edges. Divide the unexplained volume per hour by the cell area to get an equivalent depth per hour. The table gives area-weighted root mean square discrepancies in m/h. A small cell can exchange many times its own volume in one hour. **Tide forecast errors need a separate gauge comparison.**

| Region on retained triangles | Issued | Unrestricted reconstruction | Bounded reconstruction | Cells with lower squared discrepancy under bounds |
| --- | ---: | ---: | ---: | ---: |
| San Pablo channel and flats | 4.690 | 0.051 | 0.538 | 1,454 of 1,456 |
| Four eastern reaches | 10.146 | 0.105 | 0.173 | 526 of 526 |
| Full Central Bay area | 12.240 | 0.160 | 0.328 | 1,440 of 1,476 |
| Full South Bay area | 2.764 | 0.099 | 0.107 | 5,229 of 5,253 |
| Full San Pablo area | 3.917 | 0.046 | 0.458 | 2,233 of 2,248 |
| Suisun Bay and Carquinez Strait | 8.554 | 1.017 | 0.961 | 1,551 of 1,554 |

The corridor and whole-bay views overlap. The [regional check](regional_check.json) includes the portion of each triangle actually covered by the source water. An apparently better number without speed limits can conceal a direction error. The unrestricted version reversed three active Suisun contacts in the 27-state test. The bounded version eliminated those reversals. Extra circulation and pressure redistribution failed to satisfy all volume and velocity constraints at once. [Local tests](METHOD.md) explain where that mattered.

## A narrow opening between islands

The largest penalty from limiting speed occurred at 37.96301° N, 122.43400° W. Each island has only three edges in the original hydraulic grid. The model opening is 93.73 m wide. The existing OpenStreetMap and Protomaps display mask shows 66.28 m of water on that line. Neither length establishes the surveyed opening at a given tide.

At this contact, the average of the two original currents projected across the gap peaks at 0.844 m/s. The issued field peaks at 0.713 m/s, the unrestricted pressure reconstruction at 1.293 m/s, and its bounded version at 1.133 m/s. This is a local failure despite the better regional results. We found 398 contacts between different shoreline loops, of which 351 had complete support. [All contacts](island_check.json) retain the limits of the comparison.

## Is the model losing water at the shore?

An apparent crossing of a simplified bank can be part of a circulation through water omitted from a coarser polygon. In the full San Pablo area both independent ways of preparing the display polygons identified the same 71 mostly wet pockets covering 0.612 km². In an experiment that also closed the presumed original banks, summing the magnitude of flow through every small piece of the pocket edges gave 1,423 m³/s. Adding the signed flows into each pocket first left 43.2 m³/s. Most water crossing those simplified boundaries was also crossing back out at another point.

Including pocket storage reduced the remaining discrepancy at 70 of those 71 pockets in that particular experiment. Keeping the original exterior traces gave 56 of 71. Closing the banks increased the South Bay triangle residual from 0.107 to 0.219 m/h. At the registered San Pablo marsh mouths, the simplified wall transfer had almost no correlation with the expected change in storage. The [pocket tests](pocket_water.json) and [map sensitivity](map_check.json) do not justify opening a new inlet or moving a real bank.

## What helps salt and heat?

A depth average hides water moving in opposite directions. In the San Pablo shallows, reducing the reconstructed 20 layers to one lost 8.51% of gross throughflow. Two equal groups lost 0.99%. Splitting into two groups where they retain the most velocity variation reduced the loss to 0.34%. All versions kept the signed water total. The [depth test](layer_check.json) also shows why preserving the two-way signal is insufficient. Even with a smaller temperature covariance error, full shallow temperature transfer moved farther from the original source.

A second experiment kept complete pressure volumes and used a local tracer slope limited by neighboring water values. On 1,932 supported San Pablo connections, four vertical groups gave a salinity-transfer discrepancy of 6.80 psu·m³/s. A centred estimate gave 8.13 and the single-layer upstream value gave 21.36. At 559 eastern connections, the centred four-group estimate was better, 178.2 versus 183.7. Simply keeping two opposing rates while drawing from each cell's own average increased the San Pablo error to 25.33. [Full property tests](stream_check.json) cover four matched hours. Even in San Pablo, the centred method did better when computing the net contribution of those links at each water volume. No tracer was propagated through a multi-day forecast.

## What remains unresolved upstream?

Five pressure vertices account for 99.8% of the Suisun squared discrepancy on the source's complete pressure volumes with element depth. At channel 51 a straight edge appears to miss the entire original water surface. The actual two-piece exterior bends only 8.92 m away from that line. Water stored between the two changed the local budget by at most 0.08 m³/s.

Channels 51 and 300 share junction 46 and one pressure vertex. The mismatch between the incoming network and the original field's implied supply was about 6,005 m³/s RMS over 13 intervals in a deliberately broad test of that junction. Forcing the two rates into agreement required substantial reversals. At a wider cut including all 25 river connections, neighboring contributions cancelled much of the discrepancy, leaving about 2,086 m³/s RMS. The **already issued** Sturgeon edge integral against the same network was much closer at 153 m³/s RMS. Different forcing and domain boundaries prevent a ranking against actual discharge. The [boundary analysis](METHOD.md) distinguishes these three questions.

## Decision

Keep this work in research. Test whole connected pressure volumes and separate depth groups against independently measured currents through the deep core, across the flats and at the narrow opening. Check the actual time-integrated eastern boundary discharge before using its pressure as a river input. Keep the current published forecast and shoreline unchanged.

[Methods and failed alternatives](METHOD.md) · [Reproduce the audit](REPRODUCE.md) · [Lab record](../../../docs/lab-notebook/entries/bay-resolved-corridors-20261231.json)
