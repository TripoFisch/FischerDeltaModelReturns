# Can we time pulses already travelling toward Star Bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-arrival-20261231.html) · Forecast scoring · 2026-12-31 · completed

Above Star Bend, carrying water already in transit cut the first-day error from 13.982 to 8.169 m³/s. The typical miss remained larger than holding and the public forecast was still closer on common first-day points.

## Question

Can a local storage calculation or a history-only transit estimate restore first-day accuracy without damaging the two-week flow forecast?

## Method

For each of 26 earlier starts we reproduced both routes at Gridley and Boyd’s Landing above Star Bend exactly. The raw route at the lower station has no observation there. Three alternatives use its recent measurements to estimate a decaying initial offset, storage, or a travelling flow change. All three return to the same raw route after one day. No candidate reads the future measurements.

We required a full first day elapsed after publication. That removed the last partial high-flow day included in the preceding diagnostic. It reduced the first-day support to 25 starts. Four synthetic tests covered delayed pulses, stationary water, clock order, missing history and a future timestamp.

## Measured

Root mean square, absolute and signed flow errors in m³/s, distinct times and counts of recorded matches, stress windows and removal of the largest raw residual. The original 14-day horizon begins at nominal issue, with all pre-publication targets excluded.

## Results

On 2,400 first-day pairs at 2,318 distinct times, holding the last reading gave a root mean squared error of 8.275 m³/s. Tapering the initial offset gave 10.331, storage 9.275 and the travelling pulse 8.169. Mean absolute error for the pulse was 3.65 against holding at 3.25. On the 600 shared hourly pairs the existing publication scored 8.051 against the pulse at 8.395.

On the latest two complete starts the pulse scored 18.539 against holding at 17.454. On the 12 days with more variable incoming releases it scored 8.210 against 10.323. Its 14-day error was 11.277 across 16,077 pairs and 2,392 distinct times. The earlier join scored 15.585, the raw change forecast 11.356 and holding 13.895.

At Gridley on 598 shared first-day hours, the change-based route scored 0.733 against the incoming CNRFC guidance at 8.058 and holding at 0.850. On 2,681 shared hours within the 12 full runs those errors were 0.545, 7.853 and 0.522. This comparison ends at each guidance cutoff. No separate agency forecast was available at the downstream gauge.

## Physics

Water already moving down the reach can change the next day’s reading before new upstream inputs arrive. Retiring that pulse over the same six hours at every station assumes one transition time for two different flow paths.

## Prediction

The first-day travelling estimate reduced squared error by just enough to clear the one percent root mean square gate. It missed the lower absolute error requirement. All methods failed at least one test.

## Decision

Reject these three outlet changes for deployment. Retain the predeclared forward test unchanged. Examine a transition tied to the distance from each confluence.

## Limitations

All dates and controls were studied previously. Adjacent forecasts share nearly all their distant measurements. A replay over a quiet period does not establish performance after a large release.

The three updates use the past measured discharge at the outlet. The raw change forecast withholds it. The agency forecast serves both as input and as a comparator at Gridley, with no direct agency contest at the downstream site.

## Reproduction

Run the commands in README.md on the same private input digests as the original river route study. The two controls must match every quarter hour at both gauges before scoring. See gridley.csv for the exact incoming and publication comparisons.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject these three outlet changes for deployment. Retain the predeclared forward test unchanged. Examine a transition tied to the distance from each confluence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-arrival-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-arrival-20261231.json)
