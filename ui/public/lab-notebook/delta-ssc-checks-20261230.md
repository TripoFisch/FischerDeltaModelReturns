# How close is Delta suspended sediment to measurements after November 19?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-checks-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The model beat a held reading at three of five stations. The average station root mean square error was larger, 4.37 versus 3.77 mg/L. These numbers use measured turbidity converted to estimated suspended concentration.

## Question

Can we quantify suspended sediment errors separately from the uncertainty of turbidity conversions and the influence of the boundary measurements?

## Method

Use the frozen 21-day Delta trial and the November 19 reference observation archive. Keep direct measurements, derived concentrations and sediment inputs separate. Pair exact UTC quarters and report missing support.

## Measured

Match exact quarter-hour observations at Rio Vista, Mallard Island, Holland Cut, Old River at Highway 4 and Turner Cut. Apply each site's pre-existing regional conversion to the recorded FNU or NTU. Score channels on 4,624 matched observations with a separate result for each lead day. Summarize errors by giving every station equal weight.

Cross-check channel IDs and the configured point locations against the retained map lines. Keep sensor units separate. Check continuous runs of 24 identical quarters and report the influence of differences in 24-hour means.

## Results

All five station IDs agree with the nearest mapped channel. Stations lie 10–350 m from their mapped lines. The configured point and the map projection differ by 6–188 m along the modeled channel. The modeled quantity here is a whole-channel mean.

Root mean square error in mg/L was 3.10 versus 3.16 for holding at Rio Vista, 5.47 versus 6.71 at Mallard Island and 6.38 versus 6.96 at Old River. At Holland Cut the model missed by 3.12 versus 0.51. At Turner Cut it missed by 3.75 versus 1.54. The five-site average absolute error was 3.02 versus 2.39 mg/L.

At Holland Cut the model was 2.50 mg/L high on average. It varied nearly five times as much as the proxy. At Turner Cut it was 3.50 mg/L low. Differences in the 24-hour average accounted for 68% and 91% of total squared error respectively. No run of 24 identical adjacent quarters was found.

The only archived streams labeled suspended concentration were the two USGS estimates at Benicia. Both inform the sea boundary. Neither is an independent interior sediment gauge.

## Physics

The direction of the bias differs between two central Delta sites. A single change to all sediment concentrations would worsen at least one.

## Prediction

Three smaller station errors do not cancel two large losses. This diagnostic cannot establish issued forecast performance.

## Decision

Retain the local verification harness. Withhold predictive validation of the sediment layer. Keep both diagnostic failures and the boundary limitations visible.

## Limitations

Measured turbidity is real. Each mg/L value is an indirect estimate, conditional on a regional conversion. The underlying paper does not specify a turbidity unit. The archived gauge records supply no complete instrument error model or explicit quality flag at these sites. No conversion error bars are inferred.

All latest issue-time readings were retrieved later in this copy. Holding them is a retrospective benchmark. The model also used later-retrieved inputs. Calibration periods overlap and the data are serially correlated. Coverage varies from 463 to 1,258 quarters per station. The final day spans 20 hours.

## Reproduction

Run check.py with the read-only November 19 reference observation snapshot, replay ssc.npz, channels.json and a new private scratch folder. Reuse the prior issue's ordered channel IDs or generate them as described in the replay instructions. Run stations.py with the pinned Delta geometry. The archived inputs are required for exact reproduction.

## Record history

- 2026-12-30 · Recorded the five proxy checks, direct sensor search, common support and limits before inspecting the observations.
- 2026-12-30 · Scored the fixed channel means, verified sites and source units, and separated indirect sediment estimates from independent measurements.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-checks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ssc-checks-20261230.json)
