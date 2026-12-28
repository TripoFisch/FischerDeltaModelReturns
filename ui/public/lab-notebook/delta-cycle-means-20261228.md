# Is the daily salt error in the mean or in the shape of the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cycle-means-20261228.html) · Delta salinity · 2026-12-28 · completed

Nine stations consistently missed the change in the average salt level more than the shape of the tide. Six showed the reverse, including Middle River.

## Question

When the tide returns, how much of the change error comes from moving the whole cycle up or down?

## Method

Form 25 paired increments from cycle one to each later complete cycle. Split squared change error for Sturgeon, DSM2 and no change into squared mean shift times 25 plus the sum of centered errors squared. Report the mean change, bias, RMS and split. Check closure to relative 1e-10. Aggregate by sums of squares per site. Repeat pooled with inverse frequency per target cycle start.

## Measured

Call the mean the primary contributor only if it exceeds half the total squared error on both pooled weightings in all four main groups. Report the publication clock as a sensitivity. Report the reverse when the shape always dominates.

## Results

Nine stations consistently missed the change in the average salt level more than the shape of the tide. Six showed the reverse, including Middle River.

The primary complete cycles showed a modeled rise of 47.32 µS/cm at Highway 4 and 51.33 at Bacon Island. The measured rises were 5.89 and 3.31. Changes in the mean explain 93% and 98% of the squared change errors.

First Mallard showed the opposite problem in all four groups. On three primary starts, FFFC1 rose 0.266 PSU while the model lost 0.057. The nearby conductivity instrument also rose while its forecast fell.

## Physics

Moving the mean of a whole tide suggests a salt supply or dilution error. This accounting does not isolate its cause.

## Prediction

Changes in the mean dominated on 22 of 29 eligible primary records, but the same explanation did not survive the other windows everywhere.

## Decision

Trace delivery and drainage separately at Old River and the Mallard branches. Keep the solver and starting state unchanged.

## Limitations

These are December development replays through hour 119. The issues overlap. This does not establish performance on new forecasts or day 14.

The final short group does not support an inference. Different instruments can observe related water. Every comparison uses the same eligible targets for both models.

Complete cycles are selective. Of 9,075 matched primary hours, 9,025 met the two-issue minimum. ANH and RYEC1 lacked adequate support.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Trace delivery and drainage separately at Old River and the Mallard branches. Keep the solver and starting state unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cycle-means-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cycle-means-20261228.json)
