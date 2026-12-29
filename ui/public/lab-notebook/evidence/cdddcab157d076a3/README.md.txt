# Dutch tide experiments and the Eastern Scheldt

Research of 29 December 2026. No forecast score or production change.

**What worked?** Allowing the water behind a restriction to rise and fall brought calculated peak-flow ratios much closer to the historic M1000 laboratory points. A second physical model around Rotterdam reproduced the inland timing of the main lunar tide to within about five minutes on average on a verification day.

**What failed?** Correcting the Dutch gate geometry in Sturgeon brought down average Eastern Scheldt water-level errors, but the reading inside Roompot got worse. The main remaining error lies far inland. The easternmost reach has only one directly supported cross section out of twelve. This deserves a new survey-based geometry test before changing a gate coefficient.

**Why the historical average changed.** The first ordinary exterior observation arrives 79 hours after initialization. On the original 14-day calendar the previous calculation held that value backwards. Requiring exact interior and exterior times brings the three-gauge average from 65.24 to 54.78 cm. That part of the change comes entirely from which samples are counted. A fully supported restart gives 54.20 cm across 10 days 17 hours of scoring. Changing the 62-span geometry then brings it to 51.06 cm. During Storm Pia the same change improves 49.14 to 47.86 cm, but the interior during closure specifically worsens. These replays use measured exterior levels. They tell us nothing about real-time weather forecast skill.

| Evidence | Where to look |
| --- | --- |
| Physical experiments, apparatus, field dates and absent reports | [Archive guide](archives.md) and [identities](sources.json) |
| M1001 completed section comparison, M1000 aperture trial, Rotterdam verification | [Measurements and results](laboratory.md) |
| Native gate geometry, clocks, failures and all field station scores | [Eastern Scheldt](zeeland.md) |
| Independent numerical checks, reconstruction and access limits | [Reproduction](reproduce.md), [main checks](checks.txt), [precision checks](precision-checks.txt) |

The governing idea is transferable. If a marsh, strait or inlet is wrong, first establish where the pressure observations were made, which parts of the basin can store water and how long a tide takes to get there. Only then ask how much the structure itself dissipates. Nothing in these Dutch experiments sets a coefficient for San Francisco Bay.

## Registered work

- [Eastern Scheldt source recovery](dutch-eastern-scheldt-sources-plan.md) and [Rijnmond source recovery](dutch-rijnmond-sources-plan.md)
- [Completed gaps](dutch-completion-plan.md), [basin response](dutch-aperture-plan.md), [Rotterdam physical model](dutch-europoort-plan.md)
- [Native control](dutch-zeeland-control-plan.md), [timestamp support](dutch-zeeland-support-plan.md), [geometry](dutch-zeeland-gate-plan.md), [parallel direction laws](dutch-zeeland-direction-plan.md), [solver precision](dutch-zeeland-convergence-plan.md)
