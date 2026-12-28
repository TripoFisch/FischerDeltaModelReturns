# Can a tide of Holland Cut readings improve the downstream Old River prediction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-cut-arrival-20261228.html) · Delta salinity · 2026-12-28 · completed

Holland Cut readings improved Bacon Island on all four starts, but they made Highway 4 worse during the first two days in September.

## Question

Is the starting water between Holland Cut and Bacon Island better estimated by advecting the sensor record through actual reversals?

## Method

Rebuild the same forecast from 25 hours before each issue. Admit Holland Cut only if it passes the existing 25-hour support rule. During those hours use every positive reading at its actual sampled step through issue only. Set the containing wet cell toward that reading within the usual factor-of-three cap. Measure the amount of EC-volume added or removed at each insertion. Evolve it with the usual mixing, storage and signed flows. Then apply the normal OH4 and VCU procedure to the resulting prior, with neither if one is missing. Keep Holland active even on those dates as it has its own input. No further readings. Use the four unextended Old River controls, check the input gauge separately and score Bacon Island and all existing guards in the same bands and against the same simple references.

## Measured

Require two or more supported starts, a pooled Bacon Island RMS gain over 5 percent, smaller MAE, no event primary loss, no site or band more than 5 percent worse and no lost wins against the last reading. Minimum 24 readings per score. No blanket replacement without new independent data.

## Results

Bacon Island RMS fell from 44.63 to 44.57, 192.55 to 190.26, 123.73 to 116.90 and 171.22 to 161.69 µS/cm in chronological order. Highway 4 went from 8.97 to 10.43 over the first 48 hours of the September replay.

The effect at Holland Cut itself had the same sign on all four starts. That is an input site. The downstream Bacon Island record did not enter the start.

## Physics

The measured water on channel 117 reached the river through the modeled exchange. Each pre-issue insertion was booked explicitly and the original river controls repeated exactly. There were no insertions after issue.

## Prediction

Pooled Bacon Island RMS dropped 2.7%, from 137.52 to 133.81 µS/cm, over 4,337 readings. Mean absolute error fell from 121.03 to 116.75. Holding steady still won on all four starts.

## Decision

Do not promote the Holland Cut insertion. Check the timing of flow from the cut to Highway 4. Nothing was deployed.

## Limitations

October and early November had no joint river correction. Holland Cut met the 25-hour support check on all four starts. Sample counts varied from 306 to 1,344.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Do not promote the Holland Cut insertion. Check the timing of flow from the cut to Highway 4.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-cut-arrival-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-cut-arrival-20261228.json)
