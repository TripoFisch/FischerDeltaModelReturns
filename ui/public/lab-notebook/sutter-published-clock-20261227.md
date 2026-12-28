# Is the saved channel-end series the same simulation as the December trial?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-published-clock-20261227.html) · Forecast verification · 2026-12-27 · completed

Every saved channel flow differed from the December trial. There were 449 common quarter hours with both outputs and all sensor readings.

## Question

Can we attach the recently located water levels to the original flow trial without mixing releases or clocks?

## Method

Confirm site identifiers, units and elevation definition against the water field writer. Require sorted unique timestamps, no interpolation, use 379 and 383 only and original times inside the later December window. Compare the mean of both end flows to each archived reference and Sturgeon trial on every common timestamp. Check measured discharge at the same times against the earlier sensor extraction. Record all missing support.

## Measured

Require known units, at least 288 pairs spanning 72 hours, identical clocks on the common window and no model discharge differences above 1e-5 m³/s before treating this as the original trial. Otherwise label the publication separately. Stop on clock or observation identity failure.

## Results

Every saved channel flow differed from the December trial. There were 449 common quarter hours with both outputs and all sensor readings.

Sturgeon had 512 recorded times, the root 1,056. Their differences from the trial reached 57.49 and 52.95 m³/s respectively at Steamboat.

## Physics

Level and discharge have to come from the same water solution.

## Prediction

The new archive cannot supply the missing trial levels.

## Decision

Keep this snapshot separate from the development replay.

## Limitations

This is a separate publication covering only part of one earlier historical case. The root series cannot be independently identified as DSM2. No issued skill or absolute elevation comparison.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep this snapshot separate from the development replay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-published-clock-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-published-clock-20261227.json)
