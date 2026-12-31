# When should a few storm forecasts change the river outlook?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-storm-shape-20261231.html) · Forecast verification · 2026-12-31 · completed

All three ways of selecting storm forecasts lowered seasonal error relative to freezing the river at its last forecast value. None beat both the unfiltered mean and a held observation.

## Question

Can we keep real rises without being led astray by a handful of unusually wet forecasts?

## Method

Freeze the same 210 station starts and 90 original CNRFC ensemble archives as river-storm-traces. Verify the input and original trial hashes. Preserve every deterministic control hour. Default to the original daily trial on missing ensemble coverage. Use each station's own columns and no member labels across space. Use the terminal shift and the same nonnegative limit as before. Hold the last result if native ensemble coverage ends early. Require hourly equivalence against every prior control before scoring.

Evaluate three selection rules on the same forecast hours. For a regional rise test, use the gauge's shifted median unless the mean change over a 24-hour forecast block exceeds the median change and is positive. Favor the shifted mean only when at least one other main-stem site predicts a positive mean change over that block and the site's own upper tenth exceeds the endpoint. Use Bend Bridge, Colusa and Wilkins Slough together, Cache Creek at Rumsey and Yolo together. At other sites and when there is no second supported gauge use the shifted median. Treat this as evidence of a common event, not a travel-time estimate. Over a final partial block require at least six hours of shared ensemble support.

As a separate rule, trim ten percent from each end at each target before averaging. As a third alternative select the half of complete members closest to the deterministic rise or fall in the two days before handover and average their shifted tails. Compare changes from the start of that 48-hour window by mean squared difference. Keep all members tied at the cutoff. No measured future flows enter selection. All forecast clocks are those of the earlier experiment.

Require lower pooled absolute error and median station root mean square error than both the daily control and the shifted mean over fourteen days and after the deterministic horizon, lower fourteen-day median error than holding, a majority of gains among exposed sites and no station losing over ten percent relative to daily. Require no worsening in either fourteen-day measure against daily on the late-November receipt starts. Check method exposure and report unconditioned results for the complete station network. Also compare each method with both native agency summaries strictly on their own support.

## Measured

Hourly flow in cubic metres per second and changes in station-level forecast error.

Seasonal starts and overlapping starts with confirmed early gauge readings are reported separately.

## Results

All 1,352 station results from the earlier replay reproduced before grading. On the seasonal starts, matching the earlier shape cut median fourteen-day error from 24.823 to 24.656 m³/s. But the held reading scored 22.936 and at MCC this method raised error by more than ten percent. The earlier mean gave slightly lower pooled absolute error, 16.980 versus 16.996.

The paired rise test supported a larger estimate on 2,436 seasonal forecast hours across five gauges. At Bend Bridge it reduced the largest December miss from 1,528.61 to 1,481.27 m³/s. At other locations a shared positive change could still trigger a poor forecast. In the receipt cohort the absolute error rose from 8.229 to 9.180 m³/s.

Trimming improved 11 of 13 exposed stations on the seasonal starts. Median fourteen-day error fell to 24.791 and absolute error to 16.991. The corresponding receipt results improved from 1.172 to 0.992 and from 8.229 to 8.167, yet only 4 of 11 locations improved there.

The published ensemble mean remained closer on the 13,422 later seasonal readings with matching agency forecasts. Its median station error was 47.835 m³/s against 47.986 for the shape selection and 48.539 for trimming. On this measure both beat the native median at 48.880.

## Physics

A rise at multiple stations is consistent with a common storm. It does not distinguish downstream routing from correlated model error. Trimming can protect against a few extreme traces but can suppress a genuine rare flood.

## Prediction

A better network median can mask larger misses at several gauges. The three receipt starts overlap and are too few to establish that trimming works on new storms.

## Decision

Keep all three rules experimental. Test the stability of the trimmed estimate on later issues. Check how much of the held-reading advantage comes from sites with little change or tightly managed releases.

## Limitations

These are retrospective hypotheses after examining the original trial. The agency forecasts and gauges may be correlated and the previous large misses are known. A shape match does not imply a verified storm track or a release decision.

## Reproduction

See README.md for the exact prediction and assessment commands, the earlier input archive and the two distinct support masks.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep all three rules experimental. Test the stability of the trimmed estimate on later issues. Check how much of the held-reading advantage comes from sites with little change or tightly managed releases.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-storm-shape-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-storm-shape-20261231.json)
