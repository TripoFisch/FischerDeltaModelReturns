# Can two nearby salt gauges diagnose an error elsewhere in the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-neighbors-20261229.html) · Delta salt supply · 2026-12-29 · completed

The two nearest gauges improved average error across the Delta, but the rule sometimes transferred salt across the wrong branch. At Liberty Island it multiplied the last-day error by twelve.

## Question

Does the earlier agreement between Victoria Island and West Canal generalize with no handpicked neighborhoods?

## Method

Use the two nearest eligible gauges by channel distance in the frozen August map. Exclude the target and all eight gauges withheld from initialization. Freeze each pairing before the remaining dates, including periods when a donor goes silent.

Use only the two immediately preceding completed periods, each ending at least 24 hours before launch. Require that both gauges and both periods agree on the direction of the discrepancy. Subtract the smallest common magnitude from the target report. Do not alter water or salt transport.

## Measured

Mean and median station error, comparisons with holding the last reading and DSM2 QUAL, and each loss over 5% across seven lead periods.

## Results

Among 233 station periods, 70 changed and 45 improved. The mean station root mean square error fell from 433.93 to 427.01 µS/cm. The median stayed at 134.35. Sturgeon beat holding the last reading in 99 of 231 matches, up from 96.

The six withheld gauges outside the original Discovery Bay neighborhood supplied 36 periods. Eleven changed and seven improved. Their mean fell from 1,067.03 to 1,043.23 µS/cm and their median from 1,092.43 to 1,028.61. Collinsville worsened 15.0% on October 18. Within Discovery Bay’s five previously studied gauges, the mean fell from 75.77 to 67.10.

On 21 matched DSM2 QUAL comparisons, mean error fell from 853.08 to 815.23 µS/cm against 859.41 for QUAL. Wins rose from 14 to 16. These are historical comparisons on the qualifying locations and dates.

Eighteen whole station periods worsened by more than 5%. Across lead windows there were 147 such regional comparisons and three on the QUAL masks. Some repeat the same observations. On November 2 the final day at Liberty Island worsened from 10.49 to 130.54 µS/cm. The adjustment transferred a 121.29 µS/cm discrepancy from Rio Vista and Threemile Slough.

Last-day mean error fell from 434.73 to 427.89 µS/cm across 220 supported periods, but the median rose from 165.84 to 172.12. The December check likewise found improvements and a local failure.

## Physics

Nearby branches can carry different mixtures of river water, tidal return and drainage. The disagreement at Liberty Island makes a channel-distance rule alone unreliable. The comparison cannot identify the original source of the salt.

## Prediction

Larger average gains conceal individual reversals. The six earlier simulations used reconstructed boundary forcing. The rule cannot ensure that every adjusted instantaneous conductivity would remain positive.

## Decision

Reject the blanket station correction. Test whether persistence over the tide and evidence for a through route can distinguish the physically connected gauges. No active settings changed.

## Limitations

These reused historical comparisons do not prove prediction skill or identify a physical source. The adjustment sees no earlier reading from its target, but the control was already initialized at many locations.

## Reproduction

Use the source folders listed in reproduce.md. Run python -B supply.py freeze and python -B supply.py neighbors. The frozen table lists both donors for every target, the start times, signed errors and fallback reasons.

Run python -B verify.py on a copy to rerun the full sequence. The checks reproduced all 27 earlier result files exactly. All 29 input hashes also matched the independent workspace copies.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Closed after the fixed graph, full regional comparison, December stress and original input checks. The subsequent movement and sign tests have separate records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-neighbors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-neighbors-20261229.json)
