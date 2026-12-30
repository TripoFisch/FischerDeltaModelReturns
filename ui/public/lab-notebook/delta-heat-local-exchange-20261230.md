# Do shallow returns or the view of the sky explain inland temperature errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-local-exchange-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The shallow return model helped the inland channels. The bank radiation model helped western channels and hurt inland channels. Together they improved the overall station estimate a little but did worse on daily temperature changes.

## Question

Does local water storage or exchange with the banks matter more than the current air temperature approximation?

## Method

Run three independent full heat treatments on each of seven frozen water and weather histories. Hold the earlier river inputs fixed. Compare the solver and the earlier combined station estimate separately.

Replace the air-temperature proxy at receiving drains with a half-metre mixed store renewed in one day. Separately compute the sky visible from a long open channel bounded by two idealized two-metre banks. Apply both treatments in the third set.

## Measured

At six sites compare temperature and its 24-hour change on identical observations. Average root mean square error across sites and then across starts. Check both regions, omitted starts, daily events, holding the last reading and the heat ledgers.

## Results

Direct solver error averaged 0.81555°C unchanged, 0.81233°C with the store, 0.81756°C with banks and 0.81434°C with both. The store improved five sites but only four starts. Banks improved western error from 0.71847 to 0.71356°C while inland error rose from 0.93802 to 0.94767°C.

Station error averaged 0.54180°C unchanged, 0.54062°C with the store, 0.53997°C with banks and 0.53887°C together. Holding scored 0.84688°C. The combination won six starts but increased 24-hour change error from 0.25123 to 0.25237°C. Banks alone passed the event checks but failed the regional tests.

The area-weighted sky fraction ranged from 0.9915 to 0.9917. The joint response differed from the sum by less than 0.000017°C RMS.

## Physics

Shallow water exchanges heat with the atmosphere while waiting to return. Narrow channels exchange some radiation with banks instead of open sky. The two mechanisms had different regional effects.

## Prediction

None of the three treatments met all the forecast safeguards. The small mean gain from the combination did not extend to daily changes.

## Decision

Keep the original configuration. Seek measured return temperatures and bank shading before applying either change.

## Limitations

No field survey established bank height, direct shading, drain temperature or storage depth. All seven development starts come from one season. These archived replays exclude later river temperatures, but timely publication of the gauge inputs is unverified.

## Reproduction

Run review_branches.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered local thermal storage and bank radiation before running either heat treatment.
- 2026-12-30 · Completed 21 direct thermal replays. All treatments failed at least one regional, stability or event check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-local-exchange-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-local-exchange-20261230.json)
