# Should a thermometer correction stop when different water arrives?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-parcels-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Allowing a thermometer correction to fade as supply water replaced the original water nearly halved the September Rio Vista error. It helped all six gauges on average against the travel and weather simulation but did worse on the final partial day than the earlier transition.

## Question

Does following the starting water or incoming supplies explain when a local temperature correction becomes unreliable?

## Method

Use earlier conservative tracer simulations as weights between a local cycle prediction and a forecast for replacement water.

## Measured

Native temperature error, water and heat response weights, physical ranges and daily classifications.

## Results

Across 50,345 matched readings, the water-based mixture scored 0.589 °C against the linear transition's 0.612, travel and weather's 0.772 and holding's 0.847. Every station mean and all seven date means improved against travel and weather.

It beat holding on only four dates, losing in August and both September periods. The average advantage over holding stayed at least 0.108 °C with any date omitted. Week two scored 0.673 against 0.695 for the transition, while the partial last day deteriorated to 0.788 from 0.731 °C.

At Rio Vista on September 18 the error fell from 0.689 to 0.354 °C, still above the 0.221 fallback. Mean Rio Vista error declined from 0.595 to 0.472 °C. Turner Cut went from 0.377 to 0.403 °C.

Keeping the same weather for replacement scored 0.603 °C overall. Substituting the other-inflow label scored 0.599 and using thermal sensitivity 0.696 °C. Five starting-water weights exceeded one by at most 0.000000023 and were capped at one.

Green range error rose from 17.2% held to 18.9% and the white range lacked enough outside examples.

## Physics

The water tracer and heat response had different lifetimes. Returning toward the original water model also changes the assumed weather, so the gain cannot be attributed solely to the age of the water.

## Prediction

A lower mean over all dates was insufficient. The study missed the five-date test against holding and September Rio Vista was still 60% above fallback.

## Decision

Keep the mixture experimental and examine disagreement between predicted slow changes before trusting the full correction.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

Water labels are model responses. Earlier independent labels did not sum to exactly one. Only the forecast weights were bounded. The water solution was untouched.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the mixture experimental and examine disagreement between predicted slow changes before trusting the full correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-parcels-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-parcels-20261230.json)
