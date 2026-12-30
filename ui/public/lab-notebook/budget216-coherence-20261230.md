# Can a river identify its own tidal signal before the next update?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-coherence-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Choosing a tide phase only when earlier oscillations fit better than an ordinary day passed the rolling point-gauge tolerance. Two Tuolumne gauges still had small losses.

## Question

Does the past history of a repeating, energetic oscillation justify a phase-based projection without hard-coding a geographic inlet?

## Method

Keep the exact open panels, scenarios, forecasts and measured targets from the rolling study. At each issue compare past three-hour changes against the preceding tide and day.

Test self-similarity alone, oscillation strength as an additional check, and a clock contest requiring better performance than an ordinary day.

## Measured

Carry all rolling RMSE and MAE comparisons and every station safeguard forward unchanged. Compare coverage by station and by start.

## Results

Freeport one-hour flow error fell from 98.67 to 46.52 m³/s over 319 eligible surviving-write updates.

Resemblance alone and a second oscillation-strength rule missed transfer tolerances. Combining the latter with a tidal-day versus ordinary-day check passed.

On the 15-minute clock five gauge keys switched. At Modesto twelve-hour RMSE rose from 1.172 to 1.190 m³/s. All eight changed one-hour decisions there worsened.

## Physics

Only prior movement determined the choice. The algorithm sees a flow series and its available measurement clocks, without a site-specific switch.

## Prediction

On the uniform-delay scenario, Freeport one-hour RMSE fell from 37.43 to 20.29 m³/s, six-hour from 110.55 to 52.03 and twelve-hour from 117.20 to 59.45. Improvements held in each open start.

## Decision

Keep a shadow point-gauge candidate. Test stricter station protections, timing sensitivity and the filtered boundary before considering changes.

## Limitations

A station grouping may be driven by a single large tide. Even a clean result would need independent tidal locations and genuine first-receipt logs.

One active site on the surviving clock provides insufficient transfer evidence. This is a rolling gauge comparison, not a 14-day score or boundary validation.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:49 UTC.
- 2026-12-30 · Closed at 18:52 UTC. Keep a shadow point-gauge candidate. Test stricter station protections, timing sensitivity and the filtered boundary before considering changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-coherence-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-coherence-20261230.json)
