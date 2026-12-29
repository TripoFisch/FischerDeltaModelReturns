# How much of Port Chicago’s salt error is the water supply and how much is the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-source-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Both Sturgeon and DSM2 put too little salt at Port Chicago on the three shared starts. The average error within each 25-hour block accounted for 76–86% of squared error.

## Question

Are both models missing the slowly varying background, a displacement of the fast tidal signal, or a different quantity at the gauge?

## Method

Use the six archived Sturgeon margin fields and matching observations, the earlier measured km 66 survey scores and the three historical QUAL dates. Partition squared error by the mean of each sequential 25-hour block and departures around that mean, including partial blocks. Report sign, apparent clock lag within three hours and change after a quarter-hour clock stress. Compare neighboring sites and preserve mismatched support.

## Measured

Report original means, paired RMSE and count of readings, map mismatch and timing sensitivity. At least 24 matched samples per window. Clock search and contemporaneous decomposition are diagnostic only. No changing a clock, dropping a gauge or moving the comparison point.

## Results

On October 3, October 18 and November 2, Sturgeon’s mean conductivity errors were −2,536, −2,907 and −2,179 µS/cm. The slow part accounted for 79.70%, 85.81% and 75.67% of squared error. DSM2 QUAL gave 79.61%, 85.76% and 75.61%.

Within the three-hour search the best shift was 15 minutes on each shared date. This reduced Sturgeon’s error by just 13, 18 and 21 µS/cm on the same readings.

The slow shares were 42.07%, 55.01% and 49.87% on August 19, September 3 and November 19. Moving the sample to the surveyed km 66 location increased the earlier field error on all six starts.

## Physics

Possible sources include the initial salt inventory, exchange with the west and the location represented by each cross section. A block average alone cannot distinguish them.

## Prediction

A common clock adjustment would leave nearly all the error on the three paired dates. The fast component remains important on the other dates.

## Decision

Preserve the gauge clock and both sampling positions. Test salt supply and the estimate of the background separately.

## Limitations

The 25-hour means and best clock shifts use verification data after the start. They diagnose an error and cannot be used to correct a forecast.

Previously seen 2026 historical inputs. No held-out calibration period. Use archive identifiers and original clocks. Port Chicago km 64 is a reporting position, the measured series is at km 66. DSM2 comparison here is nominal.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-source-20261229.json)
