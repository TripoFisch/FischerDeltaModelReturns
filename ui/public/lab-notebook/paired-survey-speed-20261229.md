# Is the turning forecast closer to measured velocity in the new estuaries?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-speed-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The turning estimate beat holding at all nine instruments. The Bay lost accuracy in the first five days against a simpler tidal fit.

## Question

Does greater directional detail still help speed when we move to new tidal entrances?

## Method

Compare the previously fixed signed, joint, interaction, seven-period and held predictions. On the same paired profiles compute the two-layer along-channel RMS and full horizontal distance, 14-day, first-five-day and day-14 errors. Record each daily score separately. Keep checks against the latest valid issuance sample only if the final scheduled sample is valid.

## Measured

Require lower mean signed-fit axial and full-vector error than the joint model in both groups at 14 days, no mean day-14 or first-five-day regression, no individual axial loss above 5% and gains over holding the last reading at every supported site. This tests measured velocity rather than flow over an entire cross section.

## Results

Mean Bay axial RMS changed from 8.994 to 8.989 cm/s over 14 days. Holding gave 61.15 cm/s. Horizontal vector error fell from 12.096 to 11.910 cm/s. The interaction alternative did better at 8.896 and 11.750 cm/s.

The first five Bay days worsened from 8.549 to 8.865 cm/s along the channel and 11.273 to 11.508 cm/s in the plane. Day 14 improved from 10.291 to 9.834 cm/s along the channel.

Elsewhere full-period axial RMS fell from 10.186 to 9.953 cm/s versus 37.88 cm/s holding. Horizontal vector error fell from 11.025 to 10.727 cm/s. Five-day and last-day means also improved. The largest individual axial loss was 2.34% at the Charles River entrance.

## Physics

The signed turning term allows tidal rotation to modify the fitted current. Three instruments in one Bay period cannot establish a sustained improvement of 0.005 cm/s.

## Prediction

The early Bay loss violates the required forecast comparison. The earlier all-site gain on development records did not repeat.

## Decision

Reject a general replacement. Keep the turning fit as one diagnostic input for probability experiments.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods. Use previously unseen instruments only. Sensor heading and depth-bin filters change the measurement support but give no independent calibration of sensor drift.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-speed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-speed-20261229.json)
