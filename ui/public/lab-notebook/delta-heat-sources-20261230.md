# Why is the inland Delta already too cold when a forecast begins?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-sources-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The inland Delta was already 1.34°C too cold in the first 25 hours of warmup. A week later the shortfall was 1.31°C. The water cooled at nearly the measured rate. Warmer inflows had little influence inland, but Rio Vista responded strongly.

## Question

How much of the starting water temperature error is already present at the beginning of the warmup, and how much develops as river, sea, drainage and surface heat enter?

## Method

Use the same seven development starts as the local wind study. Stop at forecast issue. Keep each water flow, initial temperature and geometry fixed. Switch on nonmarine freshwater, sea water, agricultural drainage and air exchange successively, then in the reverse order. Compare each source with inflow at initial temperature or zero heat transfer.

Also track a small increment in starting water, inflows and net surface heat through the complete transport model. These perturbations indicate sensitivity. They are never fitted to the measurements.

As a separate check of surface heating during warmup, use the existing neutral bulk exchange law on the same weather, alone and in an equal blend with the original heat law.

## Measured

Compare with historical thermometers separately in the west and inland. Check matched first and final 25 hours of warmup. Compare the model's temperature change with the measured change over those intervals. Check surviving heat from the starting water against the influence of incoming water.

## Results

Across the seven starts, 39 station and date pairs met the measurement rule, with 3,896 early and 3,875 late observations. Old River at Highway 4 lacked paired coverage on October 3, October 18 and November 2.

Inland water was 1.342°C too cold in the first window and 1.305°C too cold in the last. The model cooled by 1.185°C between those windows. The instruments measured 1.222°C of cooling. The last inland window was too cold on every date.

The initial uniform water was 1.253°C colder than the first inland measurements. By the last window, modeled surface exchange contributed another 1.167°C of cooling, freshwater 0.081°C and drainage 0.025°C. Marine influence was less than 0.001°C on average. The observed cooling offset most of that modeled cooling in the error calculation.

Adding 1°C to the initial water left 0.507°C of warming inland at the final window. Adding 1°C to the freshwater ports left only 0.028°C. Adding 10 W/m² to surface heating warmed inland water by 0.149°C. These tests measure the sensitivity to a controlled change. They do not assign percentages of observed error to sources.

Rio Vista reacted differently. Warming freshwater inflows by 1°C raised the last window by 0.355°C there, compared with 0.003°C at Turner Cut. A 1°C warmer starting state left 0.302°C at Rio Vista and 0.499°C at Turner Cut.

Across western stations, bias fell from 0.540°C too warm to 0.113°C too cold. The western model cooled by 1.418°C, compared with 0.766°C observed. These averages include warm and cold misses on different dates.

The equal blend of heat laws reduced final root mean square error on all seven dates. Overall error fell from 0.922 to 0.714°C, and inland from 1.315 to 0.837°C. Western error rose from 0.611 to 0.646°C, including a 10.4% increase at Mallard Island. The bulk law alone improved inland error to 0.447°C but raised western error to 0.961°C.

All 91 calculations satisfied the heat budget. The largest relative residual was below 0.00000001. All seven original controls reproduced the earlier warmups exactly at the thermometer channels.

## Physics

The inland error precedes most of the modeled cooling. The perturbation tests also show that an initial temperature difference persists much more strongly inland than a temperature change at the external freshwater ports.

## Prediction

The two alternative exchange laws reduced inland errors but lost accuracy in the west. The comparison ends at forecast issue and cannot establish forecast skill.

## Decision

Reject both surface substitutions for general use. Test an earlier spatial initialization and check river boundary timing at Rio Vista separately. Leave operational forecasts unchanged.

## Limitations

These are development replays of warmup, and archived readings may have been retrieved later. A model channel mean and a point thermometer can differ.

The two orders give a sensitivity range. They cannot establish whether an actual thermometer, boundary, heat law or hydraulic calculation is wrong.

A surface effect includes heat transported from other channels. Freshwater includes the configured fallback for unclassified ports whenever water enters. The source effects compare idealized interventions. A large contribution from evaporation or advection need not be an error.

## Reproduction

The study guide gives the commands for reconstructing the warmup runs. The public review script rechecks stored evidence without a solver or private inputs.

## Record history

- 2026-12-30 · Registered heat-source attribution, two switching orders, perturbations and matched comparison rules before running the experiment.
- 2026-12-30 · While source runs were under way and before inspecting outcomes, added two pre-issue surface heat controls and a comparison rule.
- 2026-12-30 · Completed 91 warmup calculations with verified controls. Recorded the inland memory and Rio Vista inflow response. Rejected both proposed heat exchange substitutions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-sources-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-sources-20261230.json)
