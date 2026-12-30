# Does a better clock improve parcel tracks after a whole tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-long-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The early improvement shrank after a full tide. A separate failure at the daily file boundary complicated the result.

## Question

Does a better clock improve parcel tracks after a whole tide?

## Method

Trace all channels for thirteen hours through midnight, keeping both flow directions and the original water.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

With the original writer and six seeds, the mean fine distribution difference fell from 7.19% with quarter-hour sampling to 1.14% with the checked straight change after one hour.

After thirteen hours the corresponding distances were 24.34% and 19.01%. Only four of six date and direction groups passed the full movement rules. The curved change also passed four.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep the original result as a failed control. Resolve the file boundary before judging a new clock.

## Limitations

Each date represents one thirteen-hour interval. Comparing the distribution across channel tenths is different from following individual parcels.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep the original result as a failed control. Resolve the file boundary before judging a new clock.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-long-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-long-20261230.json)
