# Can local wind exposure explain the split in Delta water temperature errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-regions-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Mapping local wind improved measured wind speeds. It reduced evaporative cooling on both sides of the Delta, warming inland water that was too cold and western water that was often already too warm. None of the three wind methods passed the water tests.

## Question

Does the difference in wind-driven cooling between western and inland water account for their opposite response to the forecast?

## Method

Map the native forecast vectors to the historical channel grid. Keep the original air, solar forcing, inflows and water. Test a vector field and two ways of preserving wind speed when neighboring winds disagree.

Use four distinct native forecast cells, counting the shared Travis and Rush Ranch cell once. Weight each cell by the inverse square of its distance from the mapped channel midpoint. Preserve the original regional adjustment during the first 24 hours. Retain the original wind in the two river extensions outside the state map.

Average the wind vectors before calculating their speed. Compare with averaging speeds directly and with preserving the squared speed in the quadratic heat law. At the original water temperature, separate the change in heat from evaporation and the change in sensible heat. Then compare the water temperatures after transport.

## Measured

Use seven existing single-cycle forecasts. Pair weather stations and water thermometers independently. Report the western and inland results separately and check the September 18 Rio Vista loss.

Score wind speed within 30 minutes of each native three-hour forecast, requiring half the possible readings. Compare water temperature on the original quarter-hour clock. Give each station equal weight within each date, followed by equal weight per date. Use the same measured hours for every comparison with holding.

After the planned tests, examine the signed temperature error. Compare the first hour with the second week only where the same station and start have observations in both intervals. This additional check cannot change the original decision.

## Results

At four weather stations, combining the wind vectors lowered root mean square speed error from 2.456 to 2.316 m/s across 2,571 matching observations. Day one improved from 1.919 to 1.566 m/s across 189 observations.

Across 50,954 water readings, averaging wind vectors reduced temperature error from 0.870 to 0.863°C. It won six of seven starts and improved the mean when any one start was omitted. Averaging speeds gave 0.873°C. Averaging squared speeds before taking the square root gave 0.878°C.

The vector method helped all three inland stations, taking their regional error from 0.994 to 0.929°C. All three western stations lost ground, taking western error from 0.773 to 0.818°C. At Beldon Landing, overall error rose 7.4%. The two alternatives also increased western error, to 0.800 and 0.794°C.

At fixed water temperature the vector method reduced evaporative heat loss by 6.37 W/m² in the west and 10.89 W/m² inland. Sensible heat exchange offset 1.62 and 1.31 W/m² respectively. In the full transport calculation western water warmed by 0.075°C on average and inland water by 0.106°C.

On September 18 at Rio Vista, the regional forecast started 0.428°C too cold in the first hour and averaged 0.503°C too warm in week two. Local wind added another 0.041°C over the full period. Error rose from 0.510 to 0.543°C, beyond the 5% limit. Repeating recent weather gave 0.221°C there.

In the extra check, all 18 inland station and start pairs were too cold in the first hour, by 1.225°C on average. On those same pairs water remained 0.710°C too cold in week two. Across 21 western pairs the average went from 0.076°C too cold to 0.496°C too warm. Seventeen were too warm by week two.

On the 50,345 readings with a prior observation for comparison, the vector method missed by 0.866°C versus 0.847°C for holding the last reading. In week two it beat holding by 0.095°C, with errors of 0.870 and 0.965°C.

All 28 replays reproduced the shared starting water. The seven regional controls matched the earlier runs. The largest relative heat budget residual was below 0.000000004.

## Physics

Lower forecast wind speeds weakened the modeled cooling from evaporation. Sensible heat changed in the opposite direction and by a smaller amount. That explains the direction of the temperature response in these runs. The inland deficit was present before the weather change had time to produce it.

## Prediction

All three wind fields reduced measured wind error. Only averaging the wind vectors reduced overall water error, by 0.7%. It worsened the western errors and failed to beat holding across the full matched period.

## Decision

Reject all three wind changes for use in forecasts. Investigate inland starting temperatures and incoming river heat separately from the later warming in the west. Check instrument depth and timing before assigning the early deficit to the water model.

## Limitations

These are historical development periods, with later retrieval of actual measurements.

Four forecast cells cannot resolve local wind sheltering, fetch or topography. Wind over a weather station can differ from wind over water. Rush Ranch has sufficient full-period wind observations on only three starts. The measurements do not separate wind-driven heat from imported river heat.

Local heat differences describe instantaneous sensitivity at a common model temperature. The solver also transports heat from elsewhere and responds to changing water temperature. Measuring direct sensitivity at a station alone cannot attribute its entire temperature error.

The last forecast day is partial. The verified weather series extend 332 to 334 hours after issue. The repeated windows and stations can share errors. The signed error check is exploratory.

## Reproduction

Use the guide and public comparison check. Reconstructing the water trials requires the trusted mapped grid, dated inputs, earlier forecast extracts and private measurement archive. The solver controls, clocks and budgets are checked before comparing outcomes.

## Record history

- 2026-12-30 · Registered three spatial wind methods, separate weather and water tests and the heat diagnostic before scoring.
- 2026-12-30 · Completed 28 replays, checked measured wind and water, and rejected all three wind changes. Added an exploratory comparison of early and late signed errors on the same station and start pairs. All decision rules and operating defaults stayed unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-regions-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-regions-20261230.json)
