# Sturgeon 2.1.4

29 December 2026 Pacific · [Nine regional reports](https://tripofisch.com/sturgeon/) · [Release checks](lab-notebook/entries/sturgeon-214-release-20261229.json) · [Downloads](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.4)

## What visitors can use

Each map now has a readable guide that connects the watershed, measured quantities, observations and scorecard. The regional guides and [lab notebook](https://tripofisch.com/sturgeon/lab-notebook/) include Markdown views for people and search tools. The notebook contains more than 2,500 experiments, including tests that made predictions worse.

Sturgeon uses the site's first-party Umami analytics on the published pages. Panning the map stays within one page view. The tracking script drops search parameters and map fragments and respects Do Not Track. See [privacy and opt-out](https://tripofisch.com/privacy/).

## How close are the forecasts?

The [regional scorecards](https://tripofisch.com/sturgeon/) carry forward the measurements, comparison periods and competitors from [2.1.3](release-2.1.3.md). This patch leaves the operational equations and regional calibration unchanged. A forecast comparison requires the same location, quantity, lead time and observations for both models. A successful map check says nothing about predictive accuracy. Neither the current tests nor water-quality results measure fishing success.

## What the new experiments found

- **Currents at different depths.** Four earlier NOAA survey deployments in San Francisco Bay supplied 28 days of history and 14 days for verification. Accounting for turning currents reduced average along-channel error from 8.75 to 8.55 cm/s. Holding the last reading gave 73.94 cm/s. The turning method caught 88 of 280 cases of opposing flow at the two depths, up from 74, and gave two more false alarms. It also lost accuracy at Cape Henlopen. See [current errors](lab-notebook/entries/turn-transfer-velocity-20261229.json) and [reversal counts](lab-notebook/entries/turn-transfer-turns-20261229.json).
- **How sure are we about opposing currents?** We saved predictions for nine more instruments before retrieving the measurements used to check them. Accounting for the way errors at two depths move together lowered the [probability error](lab-notebook/entries/paired-survey-chance-20261229.json) by 18.1% in the Bay and 6.6% elsewhere against recent local frequencies. Simply choosing the most likely outcome caught only nine of 476 opposing flows. That makes it a poor warning system.
- **Salt in the Delta.** A change in the estimated travel of the salt front helped 75 of 109 station comparisons on three additional historical starts. Its mean error in electrical conductivity nevertheless rose from 404.47 to 409.70 µS/cm. The largest loss occurred at Port Chicago. No matched DSM2 result was available for those starts. See the [transfer test](lab-notebook/entries/depth-test-transfer-20261229.json).
- **Channel shape.** Allowing for differences in channel width improved the first 48 hours at Doughty Cut, but an earlier combination still ranked better across the region. The [width experiment](lab-notebook/entries/lake-pressure-width-20261229.json) keeps the unfavorable comparisons.
- **Salt over two weeks.** At 117 station starts in 2017 and 2018, [gradually shifting from recent conditions to a longer tidal estimate](lab-notebook/entries/front-cadence-horizon-20261229.json) lowered average 14-day conductivity error from 216.50 to 196.45 µS/cm. Holding the last reading gave 308.01 µS/cm. The trial lost to the earlier estimate at all ten gauges tested in April 2018. We designed the blend after studying these records, so it needs a fresh test.
- **How well does the improvement travel?** Across 27 inland launches and 39 coastal surveys, including the earlier surveys above, [combining the two daily tidal patterns](lab-notebook/entries/modal-return-confidence-20261229.json) reduced 14-day speed error in 57 of 66 comparisons against our earlier tidal estimate. The inland average fell from 9.78 to 9.43 cm/s. We counted several instruments from the same survey and had already studied the records. At the three inland instruments, [false alarms](lab-notebook/entries/modal-return-vector-20261229.json) rose from 402 to 420.
- **A check at 14 additional locations.** We saved the full set of predictions before retrieving any of the 14 days of measurements. [The new tide estimate](lab-notebook/entries/sweep-trial-interaction-20261229.json) reduced average speed error from 6.37 to 5.84 cm/s at eight Bay sites, with all eight improving. It improved four of six sites elsewhere. These are archived readings. We cannot establish when each reading originally reached a forecaster.
- **One warning per reversal.** A method that counted more readings correctly [found fewer distinct periods of opposing currents](lab-notebook/entries/sweep-trial-episodes-20261229.json). With 877 warnings it found 620 periods against 633 for the original tide. The comparison required the correct direction within half an hour.
- **A physical model of an island.** In a [laboratory wake](lab-notebook/entries/modal-return-edges-20261229.json), a pressure calculation that links the layers reduced the effect of changing the time step. It also produced 3,598 extra false calls near the island in fast water. The original measurement covers only part of the tank.

- **Comparison with DSM2.** In a separate [reconstruction that combined past salt measurements with simulated water movement](lab-notebook/entries/tide-window-mix-20261229.json), the trial had lower conductivity error than DSM2 QUAL in 19 of 21 comparisons. On the 15 better-matched cases, it won 13 and averaged 487.54 µS/cm against 616.17 for QUAL. Our previous method averaged 486.07 on those same cases. The replay can use water conditions learned later, so these results cannot tell us which model would have issued the better forecast.

These are historical tests of proposed methods. They remain separate from issued forecasts and from the regional scorecards.

## Reproducing the release

The Git tag contains the full scientific archive. The smaller runtime download omits the validation studies, notebook attachments and evidence snapshots. Use the full tag for the [notebook checks](lab-notebook/README.md). Historical scripts that needed maintenance have their original cited bytes preserved with the records. Compare results at the recorded station, clock and sensor depth, using the original reference inputs when available.

The [runner](../runner/README.md) checks every source file and mode even when GitHub splits a large repository listing across several requests. The [viewer guide](../ui/README.md) covers the region routes, local setup and privacy checks. The release verification file records which public pages and forecast cycles were examined. The [architecture guide](../ARCHITECTURE.md) describes the calculation and delivery paths.

Sturgeon is an educational model. It is unsuitable for navigation, emergency response, permitting or regulatory decisions.
