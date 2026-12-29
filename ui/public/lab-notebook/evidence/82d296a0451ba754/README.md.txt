# How much water moves through the Bay?

**Research results from 29 December 2026.** This study tests a possible two-dimensional tide calculation for Sturgeon. It preserves the operational solver. The experiment measures water movement and point predictions separately, since the right tide at one gauge does not imply the right discharge or local velocity.

## Three findings

1. **A single coast tide cannot replace local observations.** Across five Bay gauges in 2024 the rotating water calculation reduced the 14-day mean station error from 33.67 cm for a uniform San Francisco tide to 17.08 cm. Separate local astronomical fits scored 7.23 cm. The comparison uses historical replays with an earlier measured offset for each forecast.
2. **The upper estuary and South Bay need different explanations.** Stronger friction cut Port Chicago error from 28.96 to 14.80 cm while raising Redwood City error from 13.06 to 17.17 cm. At Martinez it helped stage but hurt current velocity. A uniform coast or friction adjustment would transfer large errors from one place or quantity to another.
3. **The physical reference matters.** A 1970s Chesapeake Bay laboratory model recorded a 1.9 ft tide at Vienna for 2.6 ft forcing. Applying the Bay research equations without refitting gave 2.031 ft, roughly 4 cm high. The result depended on the estimated entrance position and friction. This one surrogate test cannot demonstrate field performance.

## Read the evidence

| Question | Evidence |
| --- | --- |
| Which water is connected, and where are the sensors? | [Map, equations and conservation tests](methods.md) |
| Does the proposed calculation beat the tide and current references? | [Benchmarks and support by site](comparison.md) |
| Do the exchange volumes follow the old San Francisco physical model? | [Twelve approximate sections and limits of the historical source](profiles.md) |
| What was actually built and measured at Matapeake? | [Laboratory case and inputs](chesapeake.md) and [the transfer test](chesapeake-results.md) |
| How can someone independently check the results? | [Replay instructions](reproduce.md), [per-launch residual sums](issue-sums.npz), [verification](quickcheck.py) and [input index](sources.json) |

## Experiment register

* [Wet patches](prism-shoreline-plan.md), [stopped first boundary and expanded geometry](prism-cuts-plan.md), [separate mouth and harbor](prism-harbor-plan.md)
* [Water and energy budgets](prism-budget-plan.md), [coastal transfer](prism-transmission-plan.md), [rotation](prism-turn-plan.md), [shorelines and resolution](prism-walls-plan.md), [friction and the eastern load](prism-load-plan.md)
* [Meter currents](prism-currents-plan.md) and [local projections](prism-projection-plan.md)
* [The district's historical section chart](prism-district-plan.md), [Chesapeake source audit](prism-chesapeake-source-plan.md), [Chesapeake physical tide](prism-chesapeake-tide-plan.md)

All reports concern historical data, reconstructed tides or laboratory conditions. No live forecast, biological outcome, horizontal salt transport or dredging proposal is scored here.
