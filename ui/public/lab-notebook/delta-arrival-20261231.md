# Can a measured conductivity pulse be followed through the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-arrival-20261231.html) · Forecast scoring · 2026-12-31 · completed

A local tide tracked the newest conductivity better than the earlier trend on the broad sample. Moving a separate pulse between stations provided no reliable further gain. High readings and exact time matches remained weak.

## Question

Does carrying only incoming water-quality changes on plausible travel times improve a local tide forecast across the Sacramento and San Joaquin Delta?

## Method

We refitted the tides from station histories proven available at the nominal start. The local alternative required agreement on the sign of a tidal change within an hour of the fitted tide. It used that change with the latest observed level until hour 25 and returned to the earlier full prediction by hour 50.

For nine connected recipients we tested whether a measured change at the earlier station arrived after a consistent lag. We removed tidal variation and tested six-hour differences with a separate check over three recent pre-start days. A second treatment required agreement across three possible times. Cross Channel and Georgiana transfers also required a recent, coherent flow direction.

A synthetic reverse pulse initially produced a spurious positive lag because the two six-hour differences shared an endpoint. Before using any station predictions we documented that failure and added a veto for a stronger negative alignment. We retained the unguarded forms in the output. Five tests passed after this additional check and 579 original control rows reproduced.

## Measured

Median station root mean squared error, weighted absolute error, per-station wins and support, with conductivity in µS/cm and separate salinity checks in PSU. Native exact times and upper and lower tails remain separate.

## Results

Across 637 frozen forecasts there were 192 connected attempts. Of those, 71 had weak timing evidence, 25 had no sender, 18 lacked usable flow support, 19 failed the recent test and 4 were vetoed for stronger opposite alignment. Of 55 accepted fits, 46 changed the direction-agreement trajectory.

At the five active stations with 1,135 full-period matches, median station root mean squared error was 10.29 µS/cm against 10.26 for local phase and 7.05 for holding. On four active late stations it improved from 9.91 to 9.78. At four active newest stations it improved from 9.92 to 9.70 but only two stations gained and mean absolute error rose.

On all 23 conductivity stations, the new median over 12,887 full-period matches was 24.41 against the previous strict trend at 25.13, Sturgeon as issued at 79.76, DSM2 at 79.75 and holding at 46.68. The same median was obtained without the upstream pulse. Mean absolute error rose from 137.65 to 148.21. The newest 21-station median was 27.06 against 33.66 for strict trend and 28.91 for holding, yet on the broader all-issue check holding won 19.58 against 27.50.

At exact measured times the latest median worsened from 30.77 to 34.42. The newest high group worsened from 14.17 to 20.52. Day 14 was unchanged.

## Physics

Two stations can rise and fall in step because they share the tide. Positive alignment alone is weak evidence that the same water moved between them. The connected and active groups show how few stations provided usable timing information.

## Prediction

The apparent network improvement mostly comes from short-lived local anchoring. The addition of measured upstream pulses did not reliably improve the active reaches. The larger absolute errors and reduced performance on high conductivity readings argue against universal anchoring.

## Decision

Reject general adoption. Preserve the earlier independent salt test. Examine short-term weighting from pre-start station behavior without changing water or salt flux.

## Limitations

The dates were previously used for development. The control and model trend were available by publication. This does not establish the prior availability of every hydraulic and weather input. Several recent stations have only one complete forecast window.

The minimum time uses straight-line separation and a permissive speed bound. It cannot measure actual channel distance or certify direction through a tidal junction. Observation matches within 30 minutes can affect the ordering.

## Reproduction

Follow README.md and use the immutable earlier forecast digests. Check the separate direction-check.md before interpreting the two unguarded diagnostics.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Before any station predictions, the sign-reversed synthetic pulse falsely passed the lag rule. Preserve it as a diagnostic. Register a stronger-direction veto in direction-check.md.
- 2026-12-31 · Reject general adoption. Preserve the earlier independent salt test. Examine short-term weighting from pre-start station behavior without changing water or salt flux.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-arrival-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-arrival-20261231.json)
