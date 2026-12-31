# Does a better flow estimate at Gridley carry down the Feather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-route-20261231.html) · Forecast scoring · 2026-12-31 · completed

A change-based join improved December flow at Gridley and almost 50 km downstream with the outlet hidden. Missing and revised summer records prevented a decision to deploy it.

## Question

Can the new join help both Gridley and an independent gauge near Star Bend without distorting larger releases?

## Method

We passed two identical sets of river inputs through the original Sturgeon river solver on a 15-minute grid. The control joins to the agency value over a day. The candidate retains the initial offset until a real change in agency guidance removes it. We tested two Gridley cells and three travel times. The river area comes from 104 earlier USGS measurements.

We withheld Boyd’s Landing above Star Bend, routing the Feather and the Yuba tributary to it as a separate check. In an additional test, we restored the held outlet record. Another used the previous day’s flow residual when coverage allowed. Four synthetic tests checked clocks, missing values, the earlier candidate and the absence of an outlet input.

All 26 December runs required input acquisition by the nominal start, under six hours old. The summer controls used earlier calendar cutoffs on revised CDEC records and original NOAA file digests. We required a provider timestamp available by the launch as well.

## Measured

Root mean square flow error, mean absolute error and signed mean bias in cubic metres per second, along with quarter-hour pair counts and eligible starts. No stage accuracy is inferred from the area-only approximation.

## Results

On 12 completed December starts, Gridley’s mapped-cell flow error fell from 7.110 to 0.710 m³/s across 15,950 comparisons. Holding gave 0.748. One cell upstream error fell from 7.625 to 0.735. Both effects persisted at 0.8 and 1.25 times the original travel time. Over 17 completed shared windows, the mapped cell gave 0.832 against the ordinary join at 7.010 and the agency guidance at 7.956.

At the withheld downstream station, error fell from 15.585 to 11.356 across 16,077 comparisons, versus holding at 13.895. The gain survived the larger release changes. With the outlet record restored, the two models were close at 13.946 and 13.924. The earlier residual estimate had sufficient support on just two full starts.

The first day at the withheld outlet still missed by 22.659 against 14.026 for holding. The two flow joins were almost identical at Gridley across the available part of May. At a six-hour lag the revised join gave 22.889 over 704 shared points. At a twenty-hour lag it gave 23.086 against 23.060. Neither supported a complete two-week Gridley test.

No Gridley readings covered either June start. The July and August agency ZIPs matched original hashes but had later revisions. We excluded them. All 18 failed checks concerned summer coverage.

## Physics

Keeping the initial flow level when guidance changes little can prevent a sustained error from reaching the next station. The lower-station test adds Yuba at its mapped junction, without estimating the delay between Marysville and that junction.

## Prediction

The improvement held over overlapping December starts. The test is an isolated river replay, with the original solver and an area approximation shared by both cases. It does not determine performance in a different release season.

## Decision

Withhold the operational change. Preserve the candidate for a future period with large flow changes, a verified prior agency bulletin and complete downstream observations.

## Limitations

The high-variability subset uses a relative December threshold. The flow changes were small compared with summer. Overlapping starts share many readings.

The earlier area survey is a simplified shape throughout the Feather. The controlled exercise holds the release boundary and differs from a full published product. Only the primary withheld station is independent of that station’s own pre-start flow. No protected winter records were used.

## Reproduction

See README.md for commands, controls, private inputs and archive exclusions. The receipt covers all 34 start and cutoff combinations. The score table compares identical quarter hours and the checks file identifies the summer failures.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Withhold the operational change. Preserve the candidate for a future period with large flow changes, a verified prior agency bulletin and complete downstream observations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-route-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-route-20261231.json)
