# Does the shared Grant Line error persist across a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/margin-path-cycle-20261229.html) · Delta water sources · 2026-12-29 · completed

Across Doughty Cut and Grant Line East, 90.9% of the paired squared error was common to both gauges and persisted in 25-hour averages. Most of that came from a bias lasting across each run’s supported readings.

## Question

Is the large shared component in the first junction comparison a sustained level error, or do the two stations rise and fall incorrectly together?

## Method

Separate the paired error into its mean over each 25-hour block and the variation within it. Test different window origins and lengths, both control pairs and the effect of omitting each start.

## Measured

Report mean-square shares, paired sample coverage, signed bias and residual variation in the common and differential terms.

## Results

Of 5,799 paired quarter hours, 5,577 fell in 56 complete 25-hour blocks with at least 80% coverage. Five starts contributed. The November 19 start had no pair. Only four blocks qualified for October 3.

The shared bias over each start accounted for 68.0% of total squared error. Changes in the shared level from one block to another contributed 22.9%. Sustained differences between gauges contributed 4.1%, and variation within blocks made up 5.0%.

The model averaged 45.7 µS/cm low on August 19, then 34.7 high on September 3, 242.9 high on October 3, 137.4 high on October 18 and 1.0 low on November 2. These averages use only the supported blocks for each start.

Omitting one start at a time left 87.2–92.7% of total squared error in the shared block averages. The share was 91.6% over 5,077 quarter hours when starting 12.5 hours later and 92.2% over 5,736 quarter hours when using 24-hour blocks.

The shared 25-hour averages represented 78.8% of total squared error at Old River and Doughty Cut (6,470 paired readings) and 69.2% at Grant Line East and the western canal (5,597).

Even within 25-hour blocks, 72.6% of the remaining variation in the Doughty and Grant Line East errors was common. The RMS error of those fluctuations across both stations was 26.2 µS/cm, compared with 111.9 µS/cm for their shared block means.

## Physics

The error often persists at both locations together. A sustained salt supply or starting inventory error could do that. Persistent errors in water movement, tides or the readings can also shift a block mean. The sign changes across starts argue against a fixed offset.

## Prediction

This partitions the original model error. It makes no change to the predictions and supplies no new competitor ranking.

## Decision

Test the prelaunch salt inventory and the subsequent shares of Old River and canal water separately. Use the October excess and the August deficit as opposite tests of the same mechanism. Preserve the station contrast as a separate check.

## Limitations

A 25-hour block approximates a tidal day. Its mean includes unresolved river, tide and boundary error. The six starts were already examined in the unpartitioned comparison. This follow-up is exploratory.

## Reproduction

Use the guide and public ledgers to reproduce scores. The underlying development restarts require private water histories.

## Record history

- 2026-12-29 · Registered after seeing the common error at the junction and before splitting it into time components.
- 2026-12-29 · Reproduced all three time partitions and the sensitivity to omitting each eligible start. Verified the original controls and file digests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/margin-path-cycle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/margin-path-cycle-20261229.json)
