# How many bytes does it take to protect the split at a fork?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-route-size-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A changing tide can be stored in less than half the full flow bytes, with higher cost than one sample per quarter.

## Question

How many bytes does it take to protect the split at a fork?

## Method

Compress and read back complete daily streams with masks, identifiers and exceptions. Compare the cost with a single sample and all solver transfers.

## Measured

Count all compressed daily transfer bytes in the two encodings, including masks and active feature identifiers.

## Results

Grouping like bytes together reduced size on all three histories. Full five-minute transfer streams took 13.05 to 13.30 million bytes. Sampled controls took 4.90 to 4.99 million.

The first guarded slope took 6.22 to 6.38 million bytes, or 47.66 to 48.09% of the full stream. The older guarded constant took 66.57 to 67.17%. Both the ordinary and grouped bytes reproduced their intended values.

The slope saved enough space on all three histories but cleared the initial water tests on only two.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep the compressed comparison for research. Require the local balance follow-up before considering a new representation.

## Limitations

These are compressed active transfers. A map would still need geometry, storage, water properties, software support and loading tests.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep the compressed comparison for research. Require the local balance follow-up before considering a new representation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-route-size-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-route-size-20261230.json)
