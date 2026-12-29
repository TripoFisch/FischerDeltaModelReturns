# Can we correct the size of a reversing current and preserve its direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-transfer-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A correction to reversible exchange kept signs intact but missed a speed safeguard.

## Question

Can two days of signed current history constrain reversible transport?

## Method

Reuse the four New York current tests. Compare the smaller of positive and negative gross speed sums over joint pre-issue pairs. Scale only this reversing fraction in the five-day prediction, retaining the signed net, sample signs and shape within each direction. Keep the original on under 75% support or missing directions.

## Measured

Require joint MAE and RMSE gains in most pairs, no loss over 5%, unchanged reversal matches, no crossing moved more than five minutes and median absolute timing loss at most one minute.

## Results

Three of four pairs improved on both speed scores. In the fourth, RMSE rose from 0.156 to 0.179 m/s.

## Physics

Separate scales by direction preserve the mean displacement.

## Prediction

The December loss at n07010 exceeded 5%.

## Decision

Reject this transfer. Check independent quadratic damping.

## Limitations

Only the model supplies future speeds. A point velocity integral measures displacement, not the total tidal volume. Same data limits as new-york-transfer.

A meter speed integral is not a volume flux.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject this transfer. Check independent quadratic damping.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-transfer-20261228.json)
