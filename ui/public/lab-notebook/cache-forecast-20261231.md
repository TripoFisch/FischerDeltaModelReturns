# Can incoming water improve a Yolo forecast before more gauge reports arrive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-forecast-20261231.html) · Forecast scoring · 2026-12-31 · completed

At Yolo a two-store handover lowered first-day forecast error from 12.69 to 11.41 m³/s. A single store reached 10.35. Both beat the issued forecast on 20 of 27 starts, yet beat holding on just three. The improvement did not transfer to the five other river pairs.

## Question

Can a two-store handover beat the actual published forecast and holding the last reading, with the same method across connected rivers?

## Method

We routed only water known to be upstream at nominal issue or represented in the same public numerical forecast. We continued the upstream reading unchanged, used the upstream trajectory directly, or applied its forecast change to the last available reading. A fourth option began with water in transit and handed control back to the issued downstream profile as incoming water replaced it. An ideal step through each route set that weight.

We froze 822 forecasts across six paired reaches before verification, compared them with the published forecast, strict holding and the held observation in the original launch packet, and matched exact downstream times after publication. All 27 earliest daily Yolo starts supplied at least 80 percent of the first day, giving 645 target pairs. Tests covered future readings, later revisions, duplicate conflicts, causal travel and return to the public profile.

## Measured

Pooled RMSE, mean absolute error and bias in m³/s, numbers of launches and matched readings, early and late periods, station-level wins, ties and single-start omissions against each control.

## Results

At Yolo the primary two-store handover produced 11.41 m³/s root mean squared error and 2.68 mean absolute error. The public forecast gave 12.69 and 3.13, strict holding 21.29 and 4.19, and the publication hold 21.24 and 4.07. One store reached 10.35 and 2.52. Its squared-error gain survived every single-start omission. Directly continuing the last upstream flow with two stores gave 20.16.

In the last seven daily starts the single-store handover gave 20.44 against 25.09 for issued and 42.10 for holding. Holding was exact on all 14 earlier quiet starts. Including all 133 issues with adequate first-day coverage changed the ranking. One store carrying the upstream forecast change scored 9.88 compared with 14.76 for the same store with handover and 15.87 for issued.

The 13 mature daily forecasts had 1,235 matched readings. Both issued and the two-store handover scored about 3.15 m³/s overall and 9.05 in the last nominal day. Handover adds no useful long-horizon correction. At Colusa the first-day error rose from 28.24 to 70.31 with two stores. The other four comparison sites also lost ground against issued.

## Physics

A disturbance already travelling through Cache Creek can inform the next few hours. Channel speed, water diverted or absorbed, and tributary arrivals differ elsewhere. The same distance-scaled travel rule failed beyond this reach.

## Prediction

The first-day pooled gain passed neither the majority-against-holding rule nor the cross-river check. The public forecast was actually issued. These alternative calculations were built later using that archive.

## Decision

Reject a general handover. Test the separate questions of absent downstream flow and whether a route has recently reproduced the observed changes.

## Limitations

Starts and verification times overlap. Several of the December floods have been studied before. Exact times avoid measurement interpolation during verification but do not remove gauge bias or rating uncertainty.

The output is a point correction. It does not replace a channel solver or deliver a new water balance. A nonnegative bound was active often in this dry reach. The counts and internal routing residuals are in forecast.json.

## Reproduction

Use README.md and the immutable archive hashes. The generation step does not open the verification database. The verification step rejects changed predictions.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a general handover. Test the separate questions of absent downstream flow and whether a route has recently reproduced the observed changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-forecast-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-forecast-20261231.json)
