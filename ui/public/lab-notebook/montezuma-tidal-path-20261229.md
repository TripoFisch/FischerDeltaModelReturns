# Where between Martinez and the marsh does the model lose tidal travel time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tidal-path-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The observed tide peaks later at Roaring River than at Collinsville. Both Sturgeon and DSM2 put those peaks in the opposite order. A shared west-boundary time shift cannot explain the difference.

## Question

How much of the early marsh tide is already present at the boundary, and how much develops on each water path?

## Method

Compare Sturgeon, archived DSM2 water and civil-clock-checked gauges along the two river and marsh paths. Compute upstream and downstream phase on shared timestamps. Inspect incoming stage and available river inputs.

## Measured

Require original hydraulic agreement, exact observation clocks and at least 400 pairs. Report phase, amplitude and de-meaned water-level error separately for each supported location.

## Results

For the dominant 12.42-hour tide the six-start median observed delay from Collinsville to Roaring River was +15.3 minutes. Sturgeon gave −5.1 minutes. The added error was 17.4–21.7 minutes early across all starts, with each pair calculated on common observations.

Between Collinsville and National Steel the added error was 16.7–26.7 minutes early. In the opposite direction, toward Antioch and Rio Vista, the relative errors were 6.7–8.2 and 7.2–11.4 minutes late. Changing the boundary clock alone would affect both routes.

On the western approach, relative timing was 1.2–2.1 minutes early from CDEC Martinez to NOAA Port Chicago and 2.3–3.5 minutes early from there to Collinsville. The two Martinez observation sites differ by about six minutes, so treating them as the same gauge would skew this attribution.

The six-start mean de-meaned level RMSE was 0.135 feet at Collinsville, 0.385 at the historical Roaring River location and 0.478 at National Steel. Matched DSM2 values were 0.135, 0.384 and 0.478 feet. All six controls reproduced gate hydraulics and the exact imposed level. The requested Sherman and Emmaton event series had insufficient support.

## Physics

The extra early arrival belongs to the branch timing relative to the river. The slough receives tides at both ends. Branch geometry, storage, reflection and the placement of the gate sensor can influence this comparison. These short constituent fits cannot identify a unique cause.

## Prediction

These are conditional stage checks against matched observations and a matched hydraulic replay. Martinez inputs may already use the CDEC record. This test cannot establish independent 14-day forecast skill.

## Decision

Keep UTC times and inputs fixed. Test tidal storage, velocity changes through bends and physical gauge support before considering any correction.

## Limitations

The two marsh gauges established the initial timing discrepancy. Reconstructed forcing may already include measured stage. No time shift is being selected.

## Reproduction

Use fetch_path.py and the earlier clock study source checks. After the base gate runs, run path_water.py aug19 sep03 oct03 oct18 nov02 nov19 and then path_score.py.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all six starts, verified the identical boundary and compared Sturgeon with matched DSM2 stage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tidal-path-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tidal-path-20261229.json)
