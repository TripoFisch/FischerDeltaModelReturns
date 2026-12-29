# Does the returning tide carry extra salt toward Bacon Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bacon-return-exchange-20261228.html) · Delta salinity · 2026-12-28 · completed

On all four starts excess conductivity entered the north end of the Bacon Island channel and left at the south end. The net flow term was larger than exchange at both ends.

## Question

Large incoming volumes can leave again. Is the net conductivity transport along Holland Cut explained by the volume that stays, or by a difference in concentration between water entering and water returning? Which side supplies the excess at channel 106?

## Method

Use the four original 2.1.3 checkpoint control replays and the previously recorded five-minute port budgets. Keep water, mixing and station predictions fixed. Pair equal volumes in the two directions within consecutive 25-hour blocks from each start. Multiply the paired volume by the difference between the two volume-weighted donor conductivities. Assign remaining volume its own donor concentration and sign. Their sum must recover the original signed load. Report each port, including 117 into 99, 115 into 97, 111 into 94 and both ends of 106 oriented into the gauge channel. Report both the raw load and the excess relative to the matched Bacon Island mean for the block. The latter is a retrospective reference, never an input. Keep any short last block and count missing readings. Recompute at 12.5 hours and 50 hours. Verify Bacon Island errors on all four starts against the unchanged control and the last available reading at the same times.

## Measured

Stop on an input hash, clock, signed budget or prediction mismatch. Require agreement within 1e-10 of the gross load or 1e-5 absolute. Report reversals or ties. Nominate a channel end as persistently importing excess only if its net excess is positive on all starts and both alternative groupings. Call exchange dominant only if the magnitude of the summed paired term exceeds the magnitude of the summed excess from residual flow on all starts and groupings. No reranking by observation fit. No operating change from a budget diagnostic.

## Results

Excess was positive at the north end in all 12 checks and negative at the south end in all 12. These are three ways of grouping each of four historical starts.

At junction 99 in early November, channel 117 exported 2.5 m³/s of water on average, yet the concentration difference on reversing flow was large enough to import excess tracer.

The reference predictions reproduced every original sample. Bacon Island RMSE was 44.63, 192.55, 123.73 and 171.21 µS/cm against 41.36, 100.80, 53.17 and 19.72 for holding steady.

## Physics

The net volume transported excess tracer through channel 106. The paired term dominated only on three of twelve checks at the upstream mouth of 117.

## Prediction

Identical predictions and matched observations. No new forecast candidate.

## Decision

Check whether Holland Cut is already biased. Leave the solver unchanged.

## Limitations

Use the September 3, October 3, November 2 and November 19, 2026 historical starts in bay_fork_pressure_20261228 and bay_tidal_flux_20261228. Use their original issue-time states, sampling masks, baselines and evidence. Freeze SHA-256 inputs before evaluating. The last start has shorter coverage. These are historical replays. No new feed, post-issue fitting, protected archive or DSM2 substitute. A difference between directions may include trends and mixing. It cannot identify individual returning parcels or the ultimate source. Conductivity times volume is a tracer proxy. A mass conversion would require additional evidence.

Early starts include observed forcing. Later November has only 306 of 1,328 readings. A reference at Bacon is not an independent measure of each port's concentration.

## Reproduction

In tools/validation/bay_exchange_20261228 run python exchange.py --check and python -m pytest -q test_exchange.py.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the local compute server after the 2.1.3 checkpoint. Check whether Holland Cut is already biased. Leave the solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bacon-return-exchange-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bacon-return-exchange-20261228.json)
