# Can a reading collected after noon change the noon forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cutoff-observed-20261230.html) · Forecast verification · 2026-12-30 · completed

A reading at 12:10 could change a forecast labelled noon. The worker now stops measured inputs at the published quarter hour, even if the job starts later.

## Question

Should the worker stop at the published quarter hour when it reads weather, water temperature and suspended sediment?

## Method

Compare the wall clock with the published issue. Insert an observation between them, then repeat with one at the exact issue.

Run the Delta worker against a generated station database. Replace only the external work, configuration and output services needed to avoid running or publishing a real model.

## Measured

Check the generated inputs and compare the bytes written for the same issue. Test execution at a quarter hour separately.

Compare conductivity, inferred gate position, issue labels, observed timestamps, working directory names and forecast duration.

## Results

In a synthetic noon forecast the last value was 10. Adding a value of 12 ten minutes after noon raised the estimated air temperature and water temperature from 10 to 11 °C and the suspended sediment concentration from 10 to 11 mg/L. The corrected inputs stayed at 10. A reading of 12 at noon still counted in full.

With the change, readings one second or ten minutes after issue left the entire quality input file unchanged. The gate stayed closed until the second confirming flow was available at issue. The last reading kept its actual 11:50 timestamp.

Before correction, the published retrospective run requested at 12:12 used a conductivity of 11 for the noon issue. It now agrees with the noon run at 10. An offline request at 12:12 can still use the later reading. All 48 focused checks passed.

## Physics

Linear interpolation needs two readings. A later reading can change the estimated starting conditions if it brackets the issue time. A gate can also appear open too early if its second confirming observation comes from the future.

## Prediction

These checks establish which measurements reach the model. They do not measure forecast skill.

## Decision

Keep the observation cutoff and timestamp repair locally. Apply the printed issue to live runs and published replays. Offline replays keep the exact time requested. Leave historical archives unchanged.

## Limitations

Generated station inputs and simulated publication only. No protected period or historical observation archive was used.

The cutoff is based on when a reading was taken. Delayed delivery, later revisions to old observations and agency forecast publication times require separate checks.

## Reproduction

Run the synthetic comparison and the five worker checks from the repository root using the attached instructions. The test supplies its own temporary station database.

## Record history

- 2026-12-30 · Registered the control, candidate and stop rules before running the comparison.
- 2026-12-30 · The live clock comparison reproduced the issue. Added a check of publication on the retrospective path before assessing its correction.
- 2026-12-30 · Extended the clock regression to the gate rule before checking it. A second strong flow must only open the gate when observed by the cutoff. Check samples one second and ten minutes after issue.
- 2026-12-30 · Confirmed the issue in live and published retrospective workers. Retained the cutoff repair after the corrected suite and the byte comparison passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cutoff-observed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cutoff-observed-20261230.json)
