# Does weather forecasting help water initialized from nearby thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-travel-sky-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Combining forecast weather with starting water temperatures cut average error from 1.051 to 0.759 °C over six replays. On the separate September check, Rio Vista's error more than doubled. Keep this out of operation.

## Question

Can a single archived weather forecast improve travel-limited water temperature updates, including when two thermometers are absent?

## Method

At issue, estimate starting water temperatures from the previous 25 hours of eligible thermometers. Reduce each thermometer's influence as its estimated travel time through the channel network increases. Do this once using every eligible thermometer, then repeat with the target and one partner excluded.

Use forecast air and wind from a single earlier model cycle and the prior week's local dew point and cloud cycles. Keep the weather method's trailing-day estimate for agricultural drainage temperature. Apply no riverbed heat adjustment.

Compare the combination with weather alone, the temperature restart alone, the original missing-weather calculation and holding the latest measured temperature. Match the same stations and exact observation times in each comparison.

## Measured

Across six earlier starts, 43,000 measured quarters matched the model. Of these, 42,391 had a prior temperature to hold. September 18 is shown separately with 7,954 matched readings. Scoring stopped at the last available forecast weather time, hour 334, except on November 19 when hydraulics ended at hour 332.

Compute root mean square error in °C at each site during each window. Give sites equal weight within a window, then give each start equal weight. Require improvements against all three model references and limit deterioration at any station or lead to 5% over the six starts.

## Results

With every eligible thermometer the original calculation scored 1.051 °C. The temperature restart alone scored 0.958 °C and weather alone 0.864 °C. Combining them scored 0.759 °C. The combination beat the restart on five of six starts and weather alone on all six.

With each target and partner withheld, the combined error was 0.838 °C against 1.024 °C for the temperature restart and 0.864 °C for weather alone. At Rio Vista with its gauge withheld, the combined method scored 0.476 °C against 0.490 °C originally. Even with those exclusions, it improved the regional average over weather alone in all six periods. Old River at Highway 4 had no readings to score in the two October runs.

On 42,391 matching readings the combination scored 0.760 °C with all eligible gauges and 0.843 °C with gauges withheld. Holding the target gauge's last temperature scored 0.917 °C. With all eligible gauges, holding won day one, 0.245 against 0.444 °C. The combined method was closer during days two to seven, 0.621 against 0.776 °C, and in week two, 0.844 against 1.052 °C.

On September 18 the combination scored 0.850 °C with all eligible thermometers and 0.882 °C with pairs omitted. Weather alone scored 0.901 °C and the original method scored 0.921 °C. Holding the last reading scored 0.425 °C on the common samples.

The separate September 18 Rio Vista test failed in both settings. Its original 0.221 °C error rose to 0.523 °C with all eligible thermometers and 0.512 °C with the pair withheld. The limit was a 5% increase. With all eligible thermometers the restart alone scored 0.212 °C. The weather change alone already scored 0.510 °C, locating most of the loss in a change shared by both weather-driven runs.

For description only, giving each of the seven starts equal weight on 50,345 common readings, combined error averaged 0.772 °C with all eligible thermometers and 0.849 °C with pairs excluded. Weather alone scored 0.871 °C and holding the latest reading scored 0.847 °C. This additional average leaves the failed Rio Vista test and decision unchanged.

All seven weather-only runs matched their archived channel values exactly. All 28 temperature restarts completed. The largest relative heat discrepancy was 8.88 parts per billion.

## Physics

Weather affects heat transfer across the water surface and the temperature assigned to agricultural drainage. A change in these runs cannot be attributed solely to one of those pathways.

## Prediction

Both availability settings passed every six-start comparison and improved the September average against each single intervention. Both failed the separate Rio Vista test. Holding the most recent reading also did much better on the September period.

## Decision

Do not adopt the combination as a default. The September error at Rio Vista needs a separate explanation before broader use.

## Limitations

These retrospective development cases include observations retrieved after the nominal issue. The hydraulics may include information that was unavailable in real time. The additional September date was used in earlier single-method tests. No reserved forecast period was opened.

A point thermometer can differ from the channel mean. Travel times inferred from a tidal day's exchanges do not track actual particle trajectories. Holding the last reading can use a local gauge even where the paired forecast is asked to work without it.

## Reproduction

Use the offline review on the summary statistics. Replaying the solver needs the private water archives, frozen observations and exact weather drivers. The attached guide lists the prerequisites and commands.

## Record history

- 2026-12-30 · Registered the seven open starts, both availability settings, controls and thresholds before running the combined treatment.
- 2026-12-30 · Before scoring, the archived weather-only check rejected a surface-only setup. Restored the archived driver's associated agricultural drainage estimate. No treatment scores came from that discarded setup.
- 2026-12-30 · Completed the seven open periods in both settings. No default change or operational forecast claim.
- 2026-12-30 · Added a descriptive seven-start average on common samples after the decision. Rechecked the previously registered summaries and criteria unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-travel-sky-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-travel-sky-20261230.json)
