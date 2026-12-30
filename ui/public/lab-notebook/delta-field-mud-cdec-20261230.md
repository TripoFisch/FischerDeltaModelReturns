# How well do the five inland sediment conversions agree with laboratory samples?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-cdec-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The gauges we use to estimate suspended sediment have their own errors. At Holland Cut the conversion averaged 4.48 mg/L too low. At Old River it averaged 5.62 mg/L too high. Corrections learned from earlier samples helped four sites and hurt Turner Cut.

## Question

Can we improve the turbidity conversions used for the Delta audit with earlier physical samples while keeping optical instruments distinct?

## Method

Match California turbidity readings at exactly the recorded USGS collection time. Use the five site rules and their own units. Measure the separation between the California instrument and the USGS sampling location. Preserve each site as a separate comparison.

Split each site's matched dates in chronological order. Hold back the later half. Fit a single multiplier from the earlier median ratio of observed to converted concentrations, then try a separate log-log curve fitted to the same earlier dates. Require both losses to improve in both seasons at every site for a general change.

## Measured

Use 184 exact pairs, 91 earlier for calibration and 93 later for testing. Report mean signed error, mean absolute error and root mean squared error in mg/L. A positive signed error means the estimate exceeded the physical measurement.

## Results

Holland Cut had 20 later dates. Multiplying the original conversion by 1.71 reduced root mean squared error from 8.05 to 3.61 mg/L. Old River at Highway 4 had 14 dates. A factor of 0.81 reduced error from 10.93 to 7.57. Both improved in warm and cool months.

At Turner Cut the multiplier increased error from 6.67 to 10.79 mg/L over 20 days. Only three improved. At Rio Vista the error fell from 5.35 to 3.70 over 13 days, but worsened in warm months. At Mallard the error barely changed, from 83.98 to 83.71 over 26 days. One sample dominates it.

Fitting a new slope and intercept helped Holland Cut. The new curves increased squared error at the four other stations. No rule met the cross-site and seasonal requirements.

## Physics

Conversion error can look like too much or too little sediment reaching a channel. This comparison cannot identify the channel mass balance on its own.

## Prediction

The multipliers helped four sites overall, but performance moved in opposite directions by site and season. No forecast was scored in this test.

## Decision

Retain the current measurement rules. Test delayed laboratory availability and individual field visits before treating these differences as transport errors. No deployment.

## Limitations

The sensors and sample points are 4 to 720 metres apart. The largest separation is at Rio Vista. Concentrations vary across depth and across a bend. Physical samples have a 1 mg/L reporting limit, without a published precision estimate.

Laboratory analysis dates for 25 of 91 training samples are missing or too late for the first test day at their site. The next experiment checks this explicitly. These are retrospective measurement comparisons.

## Reproduction

Read the cdec section of score.json or run score.py on samples.csv. The earlier and later periods and the changes in each season appear separately. The field.py script performs the exact time, location and quality screening described in the readme.

## Record history

- 2026-12-30 · Registered after discovering incomplete USGS optical coverage, before inspecting any historical CDEC results.
- 2026-12-30 · Compared two measurement corrections across all five reference stations and opened a separate timing and influence check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-field-mud-cdec-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-field-mud-cdec-20261230.json)
