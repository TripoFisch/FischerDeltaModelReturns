# Can two water masks distinguish a small storage gain from label uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-maskloss-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the water flag on the same satellite pixels moved one net loss estimate more than adding delayed bank release. The apparent storage gain was sensitive to the measurement method.

## Question

Does the April improvement in fractional storage and delayed soil return survive swapping the optical classifier at training or verification time?

## Method

Cross earlier versus later QA and LEDAPS methods on identical visible pixels. Withhold the opposite spatial half for scoring. Compare the surface, fractional-area and delayed return estimates and check the net-loss estimates separately.

## Measured

Record majority, core and fractional errors by spatial half under both fixed and inferred release. Compare the uncertainty in earlier net loss with the soil effect.

## Results

On 2,624 eligible cells shared by 21 March and 6 April, the net surface loss on one training half was 9.016 m³/s under QA and 8.743 under LEDAPS. The second half gave 8.669 and 8.562 m³/s. The 28-day soil example added about 0.10 m³/s on the first half.

Restricting training to 2,527 cells with all pixels clear gave 9.009 versus 8.781 m³/s on the first half, and 8.713 versus 8.720 on the other.

With inferred removal, delayed soil return cleared 11 of 16 joint comparisons against the majority surface fit. Fractional initialization cleared 10. At fixed withdrawal they cleared four and seven. No alternative passed all combinations.

## Physics

A different interpretation of water along a sloping margin changes the height required to explain the footprint. The difference in inferred volume between dates then changes the estimated loss even when the physical reservoir stays the same.

## Prediction

Historical diagnostic using earlier Landsat images and modern terrain. No forecast, independent production benchmark or competitor was scored.

## Decision

Report mask sensitivity with the estimated loss and avoid selecting a soil parameter from this event alone.

## Limitations

Both quality algorithms use the same Landsat 5 imagery. The sixteen comparisons reuse pixels, masks and dates. They cannot be counted as independent events.

Common coverage falls below 90% across the earlier pair. This compares visible land only and gives neither a statistical confidence interval nor an independent discharge measurement.

## Reproduction

Use the offline steps in tools/validation/delta_flood_storage_20261230/README.md. The replay requires the previously checked New Hope image and terrain caches. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before computing how much the mask changes net withdrawal or the ordering of the storage alternatives.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-maskloss-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-maskloss-20261230.json)
