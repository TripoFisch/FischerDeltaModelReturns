# Does moving water spend the same time in sunshine as a stationary channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-daylight-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Carrying sunlight through the model improved average point error by about 0.002°C. The most useful exposure estimate beat the earlier heat estimate on six of seven dates but lost to holding on three.

## Question

Can heat carried through the network distinguish a change in local sunshine from the heat that actually reaches each thermometer?

## Method

Track four independent signals with the original five-minute flow history. Each starts at zero and new water carries none. Measure absorbed sunlight, sunlight with the same energy spread evenly through the day, time exposed per unit depth and time spent in channels. Run seven forecast starts for each signal.

Compare how the two solar signals reached the thermometers. Convert the difference to a change in effective heating using either the modelled surface exposure or the local depth and channel time. Also compare with sunlight at a fixed location since issue. Change only the weights given to earlier temperature estimates.

## Measured

Check heat exposure budgets and 50,345 common quarter-hour temperatures. Compute root mean square error for each station at each start. Average sites within a date and the seven dates equally. The solar calculation covers the first week. Its effect on the forecast weights is evaluated through 334 hours, or 332 on November 19.

## Results

All 28 exposure runs closed their budgets with relative error below 6.5 parts per billion. On the September 18 start at Rio Vista, the water at the end of the first week averaged 95.1 hours in modelled channels since issue. Allowing for varying depths gave the same surface exposure as 114.4 hours at the local mean depth.

The previous fixed projection scored 0.5466°C. Solar exposure relative to the transported daily mean gave 0.5451°C. Comparing with the stationary mean also gave 0.5451°C. Using local depth and time in channels gave 0.5444°C.

The local-depth estimate beat the fixed projection on six starts. Its smallest average advantage after omitting one start was 0.00085°C. With the other two methods the new calculation won four starts each. All three beat holding on four starts. Holding scored 0.8469°C overall.

## Physics

The varying depth along the path changed the energy received per unit volume. That difference was large enough to measure in the simulation but had little influence on predicted temperature.

## Prediction

The small average gains did not clear the required date checks. These estimates did not change downstream temperatures.

## Decision

Keep the transported exposure calculation for research and test whether it helps the timing of rapid temperature changes. Leave the solver unchanged.

## Limitations

The seven existing dates informed development. Historical gauge data were retrieved later. No independent validation or instrument uncertainty estimate was available.

Separate conservative tracers can mix differently. The ratio of their signals is an approximation. Time since issue in channel water is not the total age of that water. Equivalent exposure can exceed elapsed time if water passed through shallower channels.

## Reproduction

Run check_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered four exposure tracers and two alternative adjustments with earlier safeguards before running.
- 2026-12-30 · Completed the 28 replays. Retained all small improvements and the failed comparison against holding.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-daylight-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-daylight-20261230.json)
