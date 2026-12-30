# Does returning water remember its previous crossing of Turner Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-excursion-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Earlier crossings of the current did not predict local temperature well. Comparing each station with its own recent average improved all seven histories.

## Question

Can tidal reversals or separation of the slower river temperature offset improve the one-hour reconstruction after direct river mixing failed?

## Method

Integrate signed measured volume backward to locate a previous passage of water arriving after an hour at the current rate. Use earlier measured temperatures and hold when the crossing cannot be resolved.

Compare this estimate with holding, recent trend, the previous tide, river dilution and mixing the difference between the stations' departures from their trailing 25-hour averages. Repeat using flow magnitude in both directions.

## Measured

Use one-hour comparisons after the first 25 hours of each start. Also score the subset with an earlier crossing. The initial 25-hour mean channel volume supplies a fixed modeled scale for the dilution cases.

## Results

Mean one-hour error rose from 0.10362°C holding to 0.16406°C with crossing memory and 0.38920°C using the previous tide. On the subset with a resolved earlier passage, crossing memory scored 0.20809°C against 0.08549°C holding.

Mixing only the recent departures reduced error to 0.09218°C. Using flow magnitude without direction scored 0.09171°C. Both improved all seven starts and remained better after omitting any one.

## Physics

A parcel crossing a station on one half tide can return on the next. Its earlier temperature may be a better starting value than a distant river temperature.

## Prediction

The departure signal merits a thermometer-only transfer check. The results do not establish source-water transport.

## Decision

Reject parcel memory for this application. Test the shared temperature signal at other stations and keep the operating model unchanged.

## Limitations

A one-dimensional volume history cannot track individual parcels through a junction. Similar gains without flow direction suggest a shared thermal response. The retrospective geometry and unverified publication times prevent an issued forecast claim.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Both flow directions supported the departure signal. Added a separate transfer test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-excursion-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-excursion-20261230.json)
