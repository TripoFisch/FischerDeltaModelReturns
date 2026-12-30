# Point forecasts under imperfect thermal and weather inputs

This work continues the [storage and temperature experiments](../heat216_residence_20261230/README.md). The only allowed forecast launches are the seven historical development dates of 19 August, 3 and 18 September, 3 and 18 October, and 2 and 19 November 2026. Keep the earlier meteorology, water, matched station geometry, verified temperature archive and the original issue epoch. Later observations are for scoring alone. Do not use any protected segment, score an extrapolation as supported weather, republish historical outcomes or alter earlier records. The actual retrieval clocks do not establish timely delivery.

## Common temperature comparisons

First reproduce the [baseline errors](../heat216_residence_20261230/thermblocks.json). The additional targets are ten mapped CDEC stations, with 18,031 after-issue observed quarter hours on 40 station and launch pairs. Five have observations on all dates. Six routine instruments form a separate group of 50,345 observations with 39 pairs. All eligible stations require 168 measurements on seven UTC days and have a pre-issue reference within four hours. Use the station lists already defined by the previous independent map audit, never later measurement availability for propagation or eligibility of donors.

Preserve the earlier treatment of every duplicate, flag, range or timestamp gap. Pair water temperature to exact UTC quarters. Treat simultaneous 24-hour differences as a separate daily change score. Compute root mean square error in degrees Celsius within a station and date, average stations in each date and give each launch equal weight. Include the first hour and day, days two to seven and days eight to the end of proved weather support. A study of missing weather can define its own supported and extrapolated bands in advance.

## Decision safeguards

For a new point prediction, require a smaller full-period and second-week mean error than both the unadjusted water and holding the latest observation actually allowed at launch. Require a smaller full-period mean than the earlier [damped point forecast](../heat216_residence_20261230/thermdecay.md), and a smaller daily-change score than water and holding. A gain must occur on at least five of seven dates against both baselines together and a majority of eligible stations, without dependence on any one site or launch. Require overall improvement on the five fixed sites. Report earlier sites separately with their previous combined point forecasts. If a formula is intended for those six, its aggregate must beat their established local estimate as well.

Report all failed tests and late or missing inputs. Quarters are not independent trials. Any study comparing weather, timing or inputs rather than claiming a new temperature predictor uses its own predeclared checks. All calculations are research-only, with no ongoing or operational change and no same-issue competitor forecast here.
