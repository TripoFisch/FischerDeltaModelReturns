# Separate the water that arrives from the heat exchanged locally

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-shares-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Limiting the local trend by simulated heat loss helped on the three earlier starts and hurt on all four autumn starts. It narrowly beat holding on six dates but left larger errors than two earlier ways of estimating point temperatures.

## Question

Can shared upstream initialization and two different weather assumptions tell us when to follow a local temperature change?

## Method

Compare two predictions with identical initial water but different weather inputs. Reduce a forecast change when the two disagree. Use a passive water marker and opposite temperature perturbations to divide the estimate into water that retained heat, water that exchanged heat and replacement water.

Keep the recent measured mean and fast temperature changes in the first fraction. Allow the reduced trend in the second. Use the earlier weather fallback in the third. Compare removing the heat limit and removing both limits. Transition from the last reading over 25 hours.

## Measured

Use 50,345 identical measurement times on seven starts, no site-specific switches and no later measurements as predictors. Compare the average of station root mean square errors by date against the decaying offset, the earlier disagreement adjustment, holding and the corrected simulation.

## Results

With both limits, error was 0.739°C. Using only water replacement scored 0.665°C and removing both limits scored 0.761°C. The unmodified simulation scored 0.816°C, holding 0.847°C, the decaying offset 0.602°C and the earlier disagreement adjustment 0.580°C.

The two-limit estimate beat holding numerically on six starts. September 18 was effectively tied at 0.42523 versus 0.42528°C. The BDL thermometer worsened 6.2% against holding and Rio Vista worsened 28.3% against the unadjusted simulation.

Against the decaying offset, the two-limit estimate improved all three August and September starts but lost all four October and November starts. On October 18 error rose from 0.415 to 1.152°C. The decaying offset used the same recorded thermometer history.

Only five predicted station quarters required clipping a weight into the zero to one interval. Bounded heat sensitivity did not exceed the fraction of original water at any checked time.

## Physics

The imposed heat limit damped slow temperature changes. The appearance of a seasonal split warrants a direct test of heating and cooling using heat inputs available before issue. It does not justify selecting a method by calendar month.

## Prediction

Counting wins over holding alone would hide the large October loss. None of the three mixtures passed all prior comparisons.

## Decision

Reject the proposed weighting for current forecasts. In a separate study, test whether measured pre-issue cooling or an independent surface energy estimate can explain when the forecast changes too slowly.

## Limitations

The seven dates informed these tests. The historical archive cannot prove on-time thermometer receipt. Very small differences need not be observable in the field.

A numerical sensitivity is not a measured fraction of heat exchange. The two weather assumptions may share errors and there is no independent seasonal test.

## Reproduction

Run audit.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the three contributions and two comparison methods before computing them.
- 2026-12-30 · Completed all weighting and reference comparisons. Preserved the seasonal reversal and the near-tie in September. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-shares-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-shares-20261230.json)
