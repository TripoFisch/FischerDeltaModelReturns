# Which side of the tide carries the conductivity error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-phase-20261227.html) · Delta salinity · 2026-12-27 · completed

Incoming flow sampled water 1,867 µS/cm fresher than the mean measured over time. This effect persisted in the second week.

## Question

Is the sea measurement itself lower during the model’s incoming water, and is the relationship stable through time?

## Method

Split original reading times at MRZ by modeled incoming and outgoing boundary flux. Compare measured incoming and outgoing conductivity, time mean, water-weighted mean, phase of peaks, covariance and the fraction of incoming volume covered. Repeat for original, two-component, four-component and diagnostic inventory branches. Use the independent stage exchange calculation. Also compare pre-issue readings with modeled flow over the preceding seven days.

## Measured

Use exact input timestamps for point comparisons and integrated five-minute values for boundary loads. Report coverage and grouped mean, bias, RMSE and covariance at measured times. Compare the first 72 hours with the second week. Explain missing inputs and distinguish observations at a single station from cross-section transport. Do not tune a shift or new forecast constant.

## Results

Incoming flow sampled water 1,867 µS/cm fresher than the mean measured over time. This effect persisted in the second week.

On 148 incoming hours the four-frequency model reduced RMS error from 4,189 to 1,917. The inland forecasts nevertheless lost accuracy.

## Physics

Water weighting and time weighting give different concentrations. The strongest incoming currents coincide with relatively fresh readings.

## Prediction

A better signal at one meter can still deliver too little salt to the modeled reach.

## Decision

Test how much deep water actually enters before changing the coastal input.

## Limitations

The modeled direction is not independently measured. Available readings covered 93.5% of incoming flow on the hourly grid.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Test how much deep water actually enters before changing the coastal input.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-phase-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-flood-phase-20261227.json)
