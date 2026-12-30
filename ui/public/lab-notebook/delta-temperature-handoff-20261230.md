# Can a thermometer carry a forecast through the first tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-handoff-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Moving gradually from the last measured temperature to the estimated change over 25 hours cut first-day error from 0.348 to 0.251 °C. The change helped on every start but left a large September error at Rio Vista.

## Question

Does starting close to the latest temperature improve day one without losing the second week?

## Method

Compare a 25-hour handoff from the last reading with a correlation estimate and a taper that preserves the modeled temperature changes.

## Measured

Quarter-hour temperature errors, daily averages and range classifications at the six Bay–Delta thermometers.

## Results

The seven starts supplied 39 eligible thermometer histories, 50,345 matched quarters and 514 site-days. All 3,875 history samples were retrieved later or lacked evidence of retrieval by issue. The observed times were at or before issue.

The linear transition scored 0.612 °C overall, compared with 0.616 for the original change forecast, 0.772 for the travel and weather simulation and 0.847 for holding. It beat holding on five dates, travel and weather on six, and the earlier change forecast on seven. All single-date omissions retained the average gain.

Day one improved over holding, 0.251 against 0.259 °C. The second week remained 0.695 against 0.965 °C. The measured correlation alternative scored 0.620 overall and preserving the first modeled increments scored 0.617 °C.

Rio Vista error averaged 0.595 °C against 0.486 for travel and weather. On September 18 the transition scored 0.689 against 0.221 °C for fallback.

Green range balanced error rose to 18.1% from 17.2% held. Only ten observations outside the white range came from a single date.

## Physics

Continuity removes the immediate jump at a thermometer. It does not explain a persistent error after a full local cycle.

## Prediction

The first-day gain over holding was 0.008 °C. A 22.3% mean loss at Rio Vista against travel and weather fails the station safeguard.

## Decision

Retain the transition for further comparisons only. Test whether fast local cycles and replacement water explain the remaining misses.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

A thermometer adjustment does not change transported heat. No instrument resolution or independent fish outcome was established.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the transition for further comparisons only. Test whether fast local cycles and replacement water explain the remaining misses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-handoff-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-handoff-20261230.json)
