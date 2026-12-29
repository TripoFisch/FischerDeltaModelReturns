# Do the existing False River and Dutch Slough starts change the verdict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-western-gauges-20261228.html) · Delta salinity · 2026-12-28 · completed

The regional starts at False River and Dutch Slough reduced some large misses. The split still lost in August.

## Question

The paired replay uses Highway 4 and Victoria Canal for its restart. The regional configuration also updates both western branches. Does the split still help if their starting water is estimated from their own gauges?

## Method

Use a fixed factorial comparison. Keep the two existing Old River starts in every arm. Apply the tagged regional DSJ and FAL settings exactly as written from only the preceding 25 hours at those two sites. Compare adding these two independent starts to the original mixed model, versus the same addition with the +1 m split, versus each corresponding model before that addition. Leave the eight original withheld sites out of initialization. Respect missing readings, account separately for mass added at issue, and require the same post-issue budget, observation and water checks. No new correlation lengths. Use the four development windows, then both additional windows in the same order, including any missing support.

## Measured

Primary comparison is split versus mixed with the same western restart. Report full RMSE and MAE, bias, week two, day 14 and other original lead bands, plus last reading. Check the four-start screen and both additional periods separately. Require full and week-two gains at Holland and Bacon on three of the four and both extras with less than or equal to 5% full RMSE deterioration anywhere. Disclose changes on the two branches and the eight held sites. No substitution, parameter changes, new assimilation site or production promotion.

## Results

With the two regional starts included, October 3 Bacon error fell from 162.62 to 132.87 µS/cm when split. Holland fell from 110.21 to 84.50. At False River it rose from 336.82 to 346.66 and at Dutch Slough from 424.79 to 436.32.

August Bacon rose from 88.92 to 92.57 and Holland rose from 111.38 to 115.31. The Dutch Slough correction was skipped by the existing gauge checks in August. The False River correction was positive.

## Physics

Starting salt on the western branches affects downstream water. The existing updates do not immediately adjust the water already in storage.

## Prediction

The four initial starts passed and only one additional period passed. With the regional pair, 23 of 48 withheld station and start pairs beat holding both before and after the split.

## Decision

Keep the existing branch settings as the baseline for testing stored salt. No split activation.

## Limitations

Use the earlier four hashes and exact issue cutoffs plus the August 19 and October 18 windows in franks-additional-windows-plan.md. The analysis tests interactions between two components on the same water. Other operational restarts, weather changes and a true forecast comparison are outside it. No direct DSM2 conductivity predictions or protected reserve.

The eight withheld sites are evaluation locations in this test. The production configuration includes other starts outside this experiment.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the existing branch settings as the baseline for testing stored salt. No split activation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-western-gauges-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-western-gauges-20261228.json)
