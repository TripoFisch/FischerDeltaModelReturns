# Does averaging cloud cover hide how much sunlight reaches the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-square-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Allowing for cloud variability cooled the surface budget on average. The combined change made water temperature predictions slightly worse, even though it helped on four of the seven dates.

## Question

Can keeping the daily variation in cloud cover improve the surface heat calculation and water temperature?

## Method

Compare the original weekly cycle with separate corrections for sunlight, atmospheric longwave radiation and their combined effect.

## Measured

Radiation changes in watts per square metre, thermal budgets, matched gauge errors across seven starts and Rio Vista on September 18.

## Results

The same archived air and wind with the local weekly humidity and cloud cycle (L) scored 0.870 °C against 1.032 °C for fallback. Accounting for clouds in both terms scored 0.885 °C on the same 50,954 readings. These are root mean square errors averaged across thermometers and then dates.

Mean absorbed sunlight dropped by 4.645 W/m² while incoming longwave heat rose by 1.790 W/m². The net change was −2.855 W/m². All runs matched the full L control digest and initial history. The largest relative heat residual was below 3.7 parts per billion.

The combined trial beat L four times and fallback five times. OH4 error rose 6.57% against L. At Rio Vista on September 18, L scored 0.510 °C, both terms 0.458 °C and fallback 0.221 °C.

Changing sunlight alone scored 0.899 °C. Longwave alone scored 0.858 °C, beating L on five dates, but increased mean Rio Vista error by 9.74% over fallback. On September 18 there it scored 0.521 °C.

With prior thermometers available for 50,345 readings, holding scored 0.847 °C, L 0.871 °C, both terms 0.887 °C and longwave alone 0.861 °C. In week two these scored 0.965, 0.874, 0.898 and 0.857 °C respectively.

## Physics

The surface law depends on squared cloud fraction. Variability reduces absorbed sunlight and increases longwave warming. Here the first effect was larger.

## Prediction

Longwave alone improved the average but failed the western gauge safeguard. Changing both terms lost to the earlier weather treatment on average.

## Decision

Keep the existing forcing. Test spatial differences in the weather inputs before changing a surface law.

## Limitations

Seven historical development starts, six thermometers and incomplete final days. Later retrievals and reconstructed water flows prevent an issued forecast claim. No reserved verification dates were used.

The spread of the past seven daily cloud cycles is a proxy for future variability. The initial single-term report showed potential flux changes for both components. Recalculating the logs for all 21 treatments left the simulated temperatures and scores identical.

## Reproduction

Use the linked replay guide and the frozen input digests. The five consistency tests use synthetic inputs and aggregate tables. Full reproduction requires the reference archive.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the existing forcing. Test spatial differences in the weather inputs before changing a surface law.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-square-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-square-20261230.json)
