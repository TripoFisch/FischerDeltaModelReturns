# Do the models predict the six-hour change in salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-change-20261228.html) · Delta salinity · 2026-12-28 · completed

On the first ten starts Sturgeon beat DSM2 on salt level at 30 of 31 records, but on six-hour movement at only 13. Seven beat both DSM2 and zero change.

## Question

Where does Sturgeon predict tidal movement better than DSM2 and a flat line even if its absolute salt level is wrong?

## Method

Compare exact increments over six hours, roughly half an M2 tide, within each lead band. Require both ends in the band. Count sign hits, misses, zero changes and changes of greater amplitude than measured. Pair this with absolute RMS, MAE, bias and holding scores at the same station. Identify where changes win but levels lose and the reverse.

## Measured

Call a change advantage repeatable only at sites where Sturgeon beats zero change and DSM2 in all four main start groups over hours 6–119. Report direct wins as well as wins larger than five percent. No assumption that adjacent tides are independent.

## Results

On the first ten starts Sturgeon beat DSM2 on salt level at 30 of 31 records, but on six-hour movement at only 13. Seven beat both DSM2 and zero change.

Four records beat both references in every main group on both clocks. Only HUN and MDM won by more than 5% throughout. Middle River predicted the right sign on 75.5% of nonzero changes with only 46% of the observed spread.

At Highway 4 the six-hour error was 24.26 µS/cm against 20.12 for DSM2 and 18.66 for no change. First Mallard also lost both comparisons.

## Physics

A six-hour swing captures much of the reversing tide. It cannot distinguish phase from amplitude or identify mixing by itself.

## Prediction

There is repeatable short-term information at a few records. Two strong relative wins do not mean the modeled swing is large enough.

## Decision

Keep the transport unchanged. Track the size and sign of changes alongside absolute levels.

## Limitations

These are December development replays through hour 119. The issues overlap. This does not establish performance on new forecasts or day 14.

The final short group does not support an inference. Different instruments can observe related water. Every comparison uses the same eligible targets for both models.

Zero change needs no starting value. This is a different comparison from holding the last reading to predict the level.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Keep the transport unchanged. Track the size and sign of changes alongside absolute levels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-change-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tidal-change-20261228.json)
