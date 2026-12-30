# Do thermometers still help when the bed stores heat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-bed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Combining a heat-storing bed with small water temperature adjustments lowered average error by 4%. The two closest gauges gave a larger gain and beat holding the last reading, but made Rio Vista 29% worse.

## Question

Does a measured water temperature update add skill to a five-layer bed heat calculation?

## Method

The more aggressive network method breached the Rio Vista guard. The registration allowed one exploratory alternative. Keep more of the initial water temperature where exchange is slow relative to the channel's water volume. Use 25 hours of the other thermometers to update the water at issue, preserving the sediment heat profile underneath.

Test another exploratory alternative alongside it. Use two thermometers nearest by the number of exchanging links. Split ties equally and leave isolated water unchanged if it cannot reach two gauges. No regional labels determine this pair.

## Measured

Use the same six August to November starts, 43,219 measured temperatures and 34 station and start combinations. Each station receives equal weight within each period and each start receives equal weight in the final average. Five runs cover 14 days and the last covers 13 days and 20 hours.

Check the combined prediction against the original fallback, the water adjustment alone, the bed alone and a held reading on the common subset. A target thermometer and its partner never contribute to a water adjustment. The persistence comparison is allowed the target thermometer's own most recent temperature.

## Results

The bed and the smaller water correction together scored 1.010 °C. The original model scored 1.052 °C, the bed alone 1.020 °C and the smaller water correction alone 1.040 °C. The combination improved five of six starts against all three references, both regions and each lead band. All six station averages improved compared with the bed alone, though the difference at Turner Cut was under 0.001 °C.

On October 18 the smaller combined correction scored 0.775 °C against the original 0.748 °C. At Rio Vista its six-period average rose from 0.492 to 0.497 °C. With November 19 removed the network-wide result still improved from 1.009 to 0.985 °C.

On the 42,602 observations with a recent reading, the smaller combined correction scored 0.991 °C and holding the last reading scored 0.920 °C. Holding was much better in days one to three, 0.425 against 0.808 °C. The combined method was closer in days four to seven, 0.851 against 0.881 °C. Week two was nearly even at 1.056 against 1.055 °C.

Using the two closest thermometers on flowing paths with the bed scored 0.906 °C on the full set and 0.899 °C on the common set. That beat holding overall, including days four to seven at 0.756 against 0.881 °C and week two at 1.017 against 1.055 °C. It still lost in the first three days, 0.561 against 0.425 °C. At Rio Vista its average error rose to 0.635 °C, a 29.1% increase beyond the 5% limit.

All six bed-only reruns matched the original channel values. All 36 water adjustments completed without a rejected restart. The largest relative discrepancy in combined water and bed heat was below 25 parts per billion.

## Physics

Water temperatures may be out of balance with the sediment beneath them. The restart keeps the five sediment temperatures in each cell, adjusts only wet water stores and lets the two exchange heat after issue.

## Prediction

The smaller combined correction passed the checks against each of the three model references. The larger improvement from the two nearest thermometers failed the Rio Vista guard. Both ideas are exploratory and need testing on other periods.

## Decision

Keep only the smaller combined correction for further research. Reject unrestricted nearest-pair corrections. Test whether the direction and travel time of incoming water can explain why Rio Vista needs less adjustment. No operational change.

## Limitations

No direct sediment temperature profile verifies bed storage. Gauge location, missing readings and later data retrieval limit this to six retrospective development cases. No protected issue was opened.

The nearest-pair alternative was tested jointly with the bed. The available evidence cannot attribute its score to the pair adjustment alone.

## Reproduction

Follow the joint experiment instructions using the six matched controls. The archived checks verify channel values, measurement counts and separate energy changes. The offline script can recalculate balanced errors from the summary tables.

## Record history

- 2026-12-30 · Registered after the August 19 and November 19 network comparisons, before the remaining four comparisons and before any combined trial.
- 2026-12-30 · The graph comparison selected the exploratory volume adjustment. An initial launch from scratch could not locate the separate bed reference. Running from the documented repository directory resolved the file path before any combined results were produced.
- 2026-12-30 · Completed the combined tests and offline score checks. Keep the smaller correction for research and reject the nearest-pair method despite its better average.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-bed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-memory-bed-20261230.json)
