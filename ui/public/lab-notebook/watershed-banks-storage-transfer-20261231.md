# Can measured water already in storage beat holding the pump reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-storage-transfer-20261231.html) · Canal transport · 2026-12-31 · completed

A two-stage transfer of measured initial water improved the first five days but then lost to holding the latest Banks reading. Using subsequent observed gate water improved the longer reconstruction, confirming a need to predict the inflow.

## Question

Can measured initial water and the hydraulic history of the basin improve long-period conductivity forecasts after the direct numerical correction drifted?

## Method

Use the previous six starts and unaltered independent CLC and HBP records from the preceding 25 hours. Keep only EC. Do not open the December prospective data. The prior regional and simple controls are known, so treat this experiment as exploratory. Use the same Sturgeon salt water history, the unchanged canal routing and the previous exact HBP scoring hours.

Initialize each compartment with the last eligible HBP value or the previous 25-hour pump mean. For the prospective form, hold CLC at its own 25-hour mean or repeat the previous 25 equally spaced hourly observations. Permit at most one intervening missing hour in the cyclic approximation. Keep this daily cycle provisional as astronomical tides shift. Test each case using the same conservative one- and two-stage operators with actual volume, gate and drainage transfers. Other incoming water gets the starting concentration. Represent concentration as a passive departure from that starting water. Check storage and transfer closure, signs and bounds. Preserve the post-forebay canal travel clock.

Seal these trajectories and scores against the earlier HBP observations before obtaining subsequent CLC data. Compare each paired hour to the last Banks reading, the Banks mean, the inlet mean and the direct numerical correction. Require at least four eligible starts and both groups, 80 percent matched coverage, lower overall RMS and absolute bias, a majority of daily and start wins and lower seasonal RMS against every simple alternative at both locations. Report the four lead intervals from the preceding baseline audit and preserve all failures.

Only afterward, acquire CLC hourly observations through the same historical run ends as a physical diagnostic. These are forbidden inputs to a forecast. Interpolate actual CLC values to the hydraulic clock across intervals of at most two hours. If a longer gap intersects admission, stop the corresponding transport diagnostic at the gap and report coverage. Repeat both storage choices on known initial water and compare the same baselines. Keep development dates separate from the prospective issue.

## Measured

EC error by location, start, lead and season, conservative transfer checks and exposure to the difference between the inlet and the pump.

## Results

Registered before deriving the new stored-water trajectories or retrieving incoming CLC during their target hours. The previous six HBP control scores and the earlier CLC effect were known.

Eight estimates combined the last or average Banks reading with a held or recurring inlet signal and one or two storage stages. Over 1,948 pairs the best retrospective choice scored 39.76 µS/cm against 38.00 for holding the pump reading. Its day-one error was 12.93 against 22.80, but the second week gave 45.72 against 42.18. All choices failed the full rule.

After sealing those results, a separate historical reconstruction supplied later observations at the gate. A long August gap stopped the transport and the start was ineligible. Over 1,615 eligible pairs in the other five starts the one-stage replay from the Banks mean gave 33.14 against 40.05 µS/cm. Its absolute bias increased from 0.04 to 1.26, so it still failed. This is a diagnostic with information unavailable at forecast time.

Five numerical and report checks passed. The conservative passive conductance calculation closed below three parts in ten trillion at the recorded scale. Conductance is a salt indicator, not a direct salt mass measurement.

## Physics

Incoming water must displace older, already measured reservoir water before reaching the pump. Earlier modeling suggested a wide range of crossing times. Test a well-mixed basin and two compartments in series as distinct limits on conditional travel, with the actual gate admission sequence and canal delay. Measurements at the pump and inlet are proxies for different parts of that system.

## Prediction

With a realistic initial state, slower transport through two connected volumes may avoid changing the pump concentration too early. The earlier steady reading is a strong control. If measured inlet forcing alone does better, investigate the upstream water supply instead of calibrating the forebay on downstream observations.

## Decision

Do not replace the operational forecast. Test whether the upstream gate chemistry can be forecast more reliably and repeat on independent issues. Keep the later measured inlet separate from all forecast scores.

## Limitations

The pump instrument observes delivered water after canal passage and may differ from the true forebay state. Recurrence of a tide-scale pattern is an approximation. The final observed inlet reconstruction is explicitly retrospective.

## Reproduction

Reuse the six trusted historical salt states, not the December prospective files.

Run python tools/validation/canal_banks_storage_20261231/checks.py. The study guide describes the private inputs and locked forecast comparison.

## Record history

- 2026-12-31 · Registered the two initializations, two inlet approximations, two storage paths and a separate reconstruction with observed upstream water before any new comparison.
- 2026-12-31 · Finished the eight historical estimates first. Only after saving their comparison did we collect future CLC readings inside these old windows. No current issue changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-storage-transfer-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-banks-storage-transfer-20261231.json)
