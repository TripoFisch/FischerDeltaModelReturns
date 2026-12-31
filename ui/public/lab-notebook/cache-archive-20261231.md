# Do older Cache Creek floods rise when the simple storage model predicts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-archive-20261231.html) · River routing · 2026-12-31 · completed

In 20 separate floods, the two-store route improved on a 13-hour shift in 16. The rising-limb error fell from 3.42 to 2.68 hours and crest error from 1.60 to 1.05 hours. Earlier evidence of a penalty at the first rise does not generalize to this sample.

## Question

Does the earlier timing failure come from measuring different pulses or from the routing itself?

## Method

We obtained 700,111 rows from the public USGS discharge service. We restricted this analysis to the first five years, ending 1 October 2020. Of the 350,199 rows in this portion, 350,162 approved readings entered the screen. We rejected 36 flagged values and one off the quarter-hour grid. The next five years were reserved separately.

A sustained upstream rise selected the start. Twenty complete hourly windows remained after 23 nearby crossings were excluded. Each uses two days of prehistory and three days of comparison. Fifteen also had all 480 quarter hours at both ends. We reproduced the earlier controls, requiring exact numerical storage accounting before clipping. Four tests covered repeated peaks, gaps, numerical closure, duplicate readings and changed inputs.

## Measured

Pooled squared and absolute discharge errors in m³/s, mean absolute 72-hour volume error in m³, wins per event, signed and absolute clock differences in hours, support and numerical storage residual.

## Results

Hourly root mean squared error fell from 72.52 to 70.48 m³/s with two stores. This gain survived leaving out each storm in turn. Mean absolute error fell from 36.09 to 34.30 m³/s and mean absolute volume error fell from 8.53 to 8.48 million m³. The volume benefit was small. Holding the prior downstream median yielded 135.88 m³/s root mean squared error.

All 20 crest clocks were available. The first rise was measurable in 19 storms. The common threshold time error fell from 6.16 to 3.32 hours and the rise nearest each maximum fell from 4.53 to 2.79 hours. One store improved first-rise error to 2.58 hours but worsened crest error to 2.40 and volume error to 8.55 million m³.

For 15 storms at native resolution the two-store root mean squared error was 52.12 against 53.61 m³/s. First-rise errors were 2.45 against 3.09 hours and peak errors were 1.07 against 1.52 hours. The native volume gain was only 289 m³ per storm. The hourly two-store outlet adjustment added 24,806 m³ by clipping negatives across these 20 storms.

## Physics

Water storage broadens a pulse. How much it changes the first reported rise depends on the size of each pulse and the threshold used. Different crest heights and different water volumes can dominate a good timing score.

## Prediction

The two-store calculation passed the earlier-period screening rules. Later floods and a physical travel rule are still required. None of these comparisons supplies a forecast skill score.

## Decision

Retain the two-store route as a research comparator. Keep the operational configuration unchanged.

## Limitations

Measured upstream flow drives every method during verification. Station corrections and subsequent revisions can affect the reconstruction. No gauge uncertainty estimate accompanies these files. These storms share a reach and some occur in the same season.

A public county report excerpt later exposed peak magnitudes for February 2025. No later event selection or candidate scores entered this early analysis. A further sensitivity test excludes years mentioned in that excerpt.

## Reproduction

Follow README.md, checking requests.json and the public USGS file digests. The selectors and earlier routing equations come from cache_passage_20261231.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the two-store route as a research comparator. Keep the operational configuration unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-archive-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-archive-20261231.json)
