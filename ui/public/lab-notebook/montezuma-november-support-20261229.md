# Do the restored November readings change the picture at National Steel and Roaring River?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-november-support-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Over the whole November recovery, Sturgeon underestimated conductivity by an average of 964 µS/cm at Roaring River and 418 at National Steel. Using the actual seasonal gate schedule lowered second-week error at National Steel from 2,006 to 1,137 µS/cm.

## Question

How much did the incomplete verification record hide from the marsh comparison?

## Method

After freezing all gate, sensor and sampler variants, evaluate the November 19 predictions on newly restored readings separately. Preserve original scoring and use no extra observations in initialization.

## Measured

Report common counts, full-window and second-week conductivity RMSE, MAE and bias in µS/cm. Split the sparse original, newly restored, and combined records.

## Results

For the 332 hours after November 19, National Steel originally had no verification. All 1,325 recovered readings were used only after the hypotheses had been fixed. National Steel conductivity RMSE fell from 1,564 to 1,045 µS/cm with the seasonal log and to 1,079 with all available panels.

At Roaring River there were 328 original observations and 998 additional ones. On the new observations the error fell from 1,910 to 1,583 µS/cm with the seasonal log. The original 328 showed 1,921 to 1,583. On all 1,326 observations the second week improved from 2,461 to 1,938.

Selecting the first model cell on the downstream side of the gate scored 1,844 µS/cm at Roaring River versus 1,912 for the original position, a smaller improvement. The other four alternative samples scored 1,888 to 1,894. Holding the reported gate setting and moving either trigger never matched the seasonal log.

## Physics

A timing difference in the seasonal operation is consistent with both recovered stations. The smaller change from sampling across the gate leaves the exact instrument location open.

## Prediction

A retrospective verification extension on one historical issue cannot establish the accuracy of an operational forecast. No comparable DSM2 trajectory was verified for the new readings.

## Decision

Preserve this as a separate verification. Do not train on the recovered data or change the previous acceptance checks.

## Limitations

The parallel audit exposed National Steel’s control error before registration. Later readings can verify an old forecast but were unavailable to initialize it. No new hold or DSM2 comparison.

## Reproduction

Create the supplemental observation archive using the companion study. Run november_check.py samples and then november_check.py score after finishing the original gate experiments.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Frozen gate predictions and five alternative Roaring River samples were compared on the original and additional November support without changing selection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-november-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-november-support-20261229.json)
