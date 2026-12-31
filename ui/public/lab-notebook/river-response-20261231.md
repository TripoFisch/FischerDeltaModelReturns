# Can past errors separate a persistent flow deficit from a distorted tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-response-20261231.html) · Forecast scoring · 2026-12-31 · completed

Adapting to earlier forecast errors improved the median at Delta forks. It hurt several rivers and lost low-flow accuracy when trained only on the current release.

## Question

Can a portable response estimate learned from earlier forecast tracks help both rivers and reversing sloughs?

## Method

Strictly prior station readings were matched to already published 24-hour trajectories from the past seven days. We froze a sustained flow translation, a reduction in fast swings and a combination using the response of measured to simulated fluctuations.

We regenerated the estimates using only prior tracks from the same release. A station with insufficient training kept its original trajectory. We never opened the verification database during fitting.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

The broader history gave usable fits on 492 of 556 Bay starts. Restricting to the same release cut that to 265 and permitted none in the newest day. Across 4,698 completed-window Delta comparisons, the combined response cut median station error from 24.84 to 22.60 m³/s, with DSM2 at 24.85 and strict holding at 29.91. However, only two of five stations improved against either model. Reducing swings alone beat DSM2 at four, cutting mean absolute error from 20.05 to 16.38.

Sutter went from 45.37 to 22.60 over full windows but still lost to strict holding at 16.26. At Steamboat the same method worsened error from 24.84 to 26.40. On the newest one-day starts Sutter deteriorated from 20.15 to 26.51 with the response, while reducing swings alone scored 8.89. With only same-release training, later Delta low-flow error rose from 27.07 to 33.19.

Gridley improved from 7.14 to 4.55, well behind a strict hold at 0.69. Across fifteen inland gauges the 14-day median rose from 3.78 to 3.79 and losses to strict holding increased from five to seven. The later low subset rose from 1.35 to 2.22. Dutch full windows showed a small improvement but the Columbia, Puget Sound and New York deteriorated.

## Physics

Muting fast swings alone is useful at Sutter. A translation can go stale at a release change. The tests do not conserve the displaced water and are unsuitable for driving an adjacent channel.

## Prediction

There is promise for a water-conserving hydraulic trial at the fork. The station response methods fail the cross-region and release checks.

## Decision

Reject all three as operational corrections. Test the changing area and momentum of the mapped channels in a coupled water balance.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Use the repository Python modules plus river_memory, salt_provenance and salt_vintage dated 20261231. Run response.py with the original forecasts.jsonl, private ledger folder and a fresh directory. Its receipt locks both generated candidate files. Then run verify.py with that directory, the private Dec 31 00 UTC observations database and a fresh scoring directory.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all three as operational corrections. Test the changing area and momentum of the mapped channels in a coupled water balance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-response-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-response-20261231.json)
