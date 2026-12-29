# Which new estuaries will challenge the Bay uncertainty estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-sites-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Oakland Inner Harbor lost profile support before launch. We kept the other three Bay instruments and six outside the Bay.

## Question

Can we find ten entirely separate deployments using station metadata alone?

## Method

Screen the archived NOAA inventory in increasing station order for SFB12 after SFB1208, CFR16 in the Cape Fear area, STX18 on the Texas coast and BOS11 around Massachusetts. Take at most four in the Bay and two in each other campaign. Apply the earlier screen to at most eight candidates in each group, preserving short deployment, cadence and bin rejections. Stop after these groups even if a site is missing.

## Measured

Require the inventory and launch-centred masks defined in the scope study. Keep earlier deployment receipts separate and exclude any overlap. No replacement selections once velocities are seen.

## Results

Of 26 catalogue entries considered, 14 were too short and two more missed the required complete days. Ten passed the metadata screen.

Only 1,835 qualifying Oakland profiles were available during the first three weeks and none in the calibration week. We left its target unopened.

The other nine produced 10,080 usable Bay observations and 20,153 elsewhere. Treasure Island, Alcatraz and Raccoon Strait all had 3,360 valid observations.

## Physics

Deployment length alone cannot establish that both halves of the sampled water column have usable readings.

## Prediction

The calls were frozen on the original minute grid. The archive contains actual timestamps, including one-minute shifts.

## Decision

Keep the station selection unchanged and include the six-bin instruments in the primary test.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods. Use previously unseen instruments only. Sensor heading and depth-bin filters change the measurement support but give no independent calibration of sensor drift.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-sites-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-sites-20261229.json)
