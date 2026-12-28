# Does excess Sacramento water explain the late loss of Delta salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-salt-response-20261227.html) · Delta salinity · 2026-12-27 · completed

With the previous fixed Sacramento input, late error fell from 1,420.5 to 223.0 µS/cm. Error more than doubled in both the day 3–5 and day 6–10 groups.

## Question

The earlier controlled inlet sensitivity corrected large late flow errors but harmed early flow. Did this particular upstream error also travel to the salt gauges in time?

## Method

Replay the November 19 12 UTC case through the full transport driver with the previously registered fixed Sacramento tidal mean after issue. The original mixed forcing is the control. Compare both free and original initialized branches on each forcing. Keep salinity boundary values fixed, including external concentrations and any model-driven flow effect on loads. Verify the same pre-issue state, analysis observations and initial salt adjustment. Trace the same in-memory change to volume from the preceding inlet trial.

## Measured

Check water against the saved hydraulic candidate on the extracted channels. Score the measured daily means on all 58 eligible withheld station-days against the previous free, original initialization, modified water versions and issue-time hold. Split days 1–2, 3–5, 6–10 and 11–14. Keep missing gauges explicit. Report changes to mean error, absolute error and final partial day. Track the conductivity-volume accounting including initialization.

## Results

With the previous fixed Sacramento input, late error fell from 1,420.5 to 223.0 µS/cm. Error more than doubled in both the day 3–5 and day 6–10 groups.

The whole-event initialized error changed from 747.5 to 743.3. The free branch worsened from 800.9 to 853.4.

## Physics

The salinity response follows a 181 million m³ change in incoming water. Stored sample flows and volumes matched the hydraulic sensitivity. Concentration inputs and analysis at issue were unchanged.

## Prediction

Earlier harm largely offsets the late gain. The control and candidate differ in forcing.

## Decision

Keep the original forecast boundary. Test the physical timing of the late inflow.

## Limitations

One storm. Five sites supplied 58 days of matched measurements. The last day has 20 hours.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the original forecast boundary. Test the physical timing of the late inflow.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-salt-response-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-salt-response-20261227.json)
