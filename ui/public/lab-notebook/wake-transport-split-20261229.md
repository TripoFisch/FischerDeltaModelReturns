# Can the astronomical clock drive the mean while a different calculation drives the split?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-split-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Most of the gain came from the predicted average speed. Combining earlier and new layer contrasts helped a little more.

## Question

The channel average and vertical difference can respond to different mechanisms. Does keeping the earlier estimate of shear help an astronomy-driven forecast?

## Method

Keep the local product and signed friction model’s mean. Try the observed seven-frequency fit to shear, the prior agreement estimate of shear and an equal-weight combination of that estimate with the locally distorted astronomical shear. Also reverse the exchange by retaining the earlier mean and substituting locally forced shear. Preserve each specified mean within 1e−12 m/s. These are fixed choices for all instruments.

## Measured

Score each instrument and their equal-weight average against holding steady, the seven-frequency forecast and its agreement correction. Keep presence and direction of opposing layers, false calls, both turn directions with 90-minute misses, week and day-14 RMS velocity. Require no losses above 5%, lower mean error and final-day error, no timing, hit or false-call losses and improvement over holding at all sites for further testing. Check full rank, conditioning and exact layer reconstruction. No promotion from these periods alone.

## Results

The new average with the original split scored 11.99 cm/s. The earlier agreement split gave 11.84, and averaging it with the new split gave 11.83. Keeping the original mean and changing only the split gave 13.98.

The combined split found 482 of 1,425 opposing readings with 501 false calls. The earlier agreement estimate identified 541 with 727 false calls. The combined method missed the timing requirement on ebb at 19.90 versus 14.21 minutes.

Every specified mean and the reconstructed layer velocities closed within 1e−12 m/s.

## Physics

The phase of the average current places a narrow limit on when opposing layers are possible.

## Prediction

Changing the shear estimate alone cannot explain the main forecast improvement.

## Decision

Retain the mean and split comparison as a control. Look for a timing correction in the shared velocity.

## Limitations

These layer means cover only the heights measured by the instruments.

Use exactly the 14 NOAA primary profiles of the impedance study, at their recorded UTC times. Keep 28 days of prior observations and verify on the following 14 days. The sites span US estuaries, including the Bay and the Atlantic. These periods are now development data. Do not read new observations or use observed future flow to form the design. Fit once per issue using earlier measurements only. Treat astronomy as a deterministic driver known at issue. No salinity or DSM2 claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-split-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-split-20261229.json)
