# Sturgeon 2.1.3

28 December 2026 UTC · [All nine regional reports](https://tripofisch.com/sturgeon/) · [Release checks](lab-notebook/entries/sturgeon-213-release-20261228.json) · [Download](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.3)

## What changes for users

- The Bay–Delta viewer uses more detailed shoreline information for ambient particles. A display bank limits where a dot is drawn. Tracer mass, actual modeled locations and the hydraulic network still require their own checks.
- The forecast history can recover missed tidal comparisons from surviving issued fields and publication receipts. Missing records stay missing if either is unavailable. Daily scores use matched observations. The previous reading and available prior average provide simple checks.
- The Rhine–Meuse cycle checks the age of the last complete North Sea fetch and retries sooner. A source outage can still leave gaps.
- Each region has its own public page metadata and direct links. The site and viewer use a common release number and keep earlier scorecards readable.

## What changes in the model

- River routing uses a common measure of travel time across reaches for forecasts, scenarios and ensembles. The Gridley discharge check uses the mapped gauge position. Tributary heat and water are mixed at the same step, and thermometer comparisons use their station locations.
- Adaptive Delta transport accounts for unequal inner time steps. The solver retains the original water and tracer budgets. The release includes the associated station, shoreline, flow, heat and history tests.

## What the evidence supports

The regional report cards preserve the same measurements as 2.1.2. This keeps their dates, sites and competitors intact. A new score requires an issued forecast, a matching observation and the right lead time. Neither historical replays nor longer reach establish that a model beats another. Water conditions alone do not establish a catch forecast.

At Bacon Island, 98.6–99.8% of the squared error across the four historical starts came from differences in 25-hour averages. Separating the two Holland Cut side arms increased error slightly. Connected marsh storage helped both Mallard gauges on one start and hurt both on the other. The two-dimensional Sacramento fork experiments prescribed flow. None of these three changes enters the operating model. See [maps, methods and measured errors](../tools/validation/bay_fork_pressure_20261228/README.md) and [all matched stations](../tools/validation/bay_fork_pressure_20261228/matched.md).

The [architecture guide](../ARCHITECTURE.md) describes the solver, forecast and browser boundaries. The [previous release](release-2.1.2.md) remains available for reproducing older runs. Operational archives, external feeds and credentials are separate from release assets. This educational model is unsuitable for navigation, emergency response or regulatory decisions.
