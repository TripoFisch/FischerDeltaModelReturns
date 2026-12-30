# What controls daily changes in Delta water temperature?

The [prior two-member forecast](../heat216_tidal_20261230/README.md) improved average temperatures. It missed a little more of the daily change at the ten additional thermometers. The primary [decision rules](design.md) demand performance on both. All trials are historical development checks. Nothing in this folder alters a running forecast or fills a missing reading.

## The size and source of the miss

An error in a change can occur even when the absolute temperature is close. Each change compares the water at two actual measurements exactly 24 hours apart. There are 46,089 pairs at the six earlier sites and 16,612 at the ten others. At each station and launch, compute root mean square error in °C on the matching observations. Average gauges in each launch and then give each launch equal weight. Exact full-window scores also appear in the [paired control](../heat216_tidal_20261230/pairshadow-checks.json). Holding the latest measured temperature always predicts zero change.

| Thermometers and cutoff | Holding | Original physical estimate | Prior two-member estimate |
| --- | ---: | ---: | ---: |
| Six, fresh | 0.2679 | 0.2473 | 0.2471 |
| Ten, fresh | 0.3621 | 0.3522 | 0.3531 |
| Six, four hours late | 0.2679 | 0.2478 | 0.2474 |
| Ten, four hours late | 0.3621 | 0.3516 | 0.3526 |

At the ten additional gauges, the [central 95% interval](changedrops-checks.json) from resampling whole launches for the change in error was −0.0077 to +0.0092°C with fresh measurements. Both benefit and harm remain possible. The size of this difference warrants particular caution about observational precision and the small number of launches.

- [Exact partition](changedrops.md). Express the predicted reading as its anchor plus three terms. These describe the bulk return toward the modeled channel temperature, local fluctuations from sunlight and tide, and the slower changes borrowed from other channels. Multiply the difference of each term by the sum of the two errors. Their sum gives the exact change in squared error. This is an accounting identity. Large positive and negative contributions can cancel, and two dependent terms need not represent independent causes.
- [Time of day](changedrops.json). A second partition uses the squared daily average of the errors and variation within each day. The ten-gauge increase of 0.000436°C² comprised a 0.000594°C² increase in the daily averages, offset by 0.000158°C² less within-day error. The loss appeared both by day and night and mainly in the second week. Averaging squared errors differs from squaring the average of station errors.
- [Regional coherence](changeair.md). On 86 days, after removing the average for each launch, the correlation between the additional gauges' mean error in 24-hour changes and the same day's air error was 0.688. The preceding day gave 0.333. That comparison uses weather measurements obtained later and cannot be used as forecast input. The correlation alone does not identify causality.

Each nonempty row in [changedrops.json](changedrops.json) lists the number of matched changes, original and two-member errors, the signed contributions from bulk, local and transferred terms, each method's squared daily-average error, then the RMS of the actual change. Daylight uses positive model shortwave at the second instant. The [signed weather diagnostic](changeair.json) counts matched pairs and occupied UTC hours before listing mean errors under original, regional, daily-change and paired air. It requires 12 hours in each sensor-day. The weather join requires at least two thermometers in the group and consecutive days of previously verified air reports.

## Alternatives

- [Gradual replacement](changeblend.md). The original weather weight decays exponentially with the modeled surface heat-loss derivative divided by heat capacity per square metre. The shift helped daily changes but surrendered some of the later temperature improvement. Reversing it or using a one-day time scale did not clear the checks.
- [Different air for different parts of the prediction](changecross.md). Substituting only donor trends reproduced the tradeoff. [Distributed transit times](changetanks.md) added delay and dispersion through two idealized stores. Signed input equals released increments plus unspent inventory. The flows are surrogates for transit, and a delayed temperature increment is not a measured parcel or a full thermal ledger.
- [Persistent weather changes](changeaccum.md). A fixed local daily cycle with retained forecast increments improved second-week air estimates but lost over the whole period. [Wind travel](changefront.md) shifted the western and eastern air fields toward a common point. It worsened regional error. [Diurnal replacement](changecycle.md) retained the slow weather forecast but added recent local daily fluctuations. The paired air remained stronger overall.
- [Direct heat replays](changeforcing.md). The air forecast enters a physical water solution at each step before any thermometer adjustment. Each new run uses the matching heat, cooling and donor fields. See the [interpolation note](interpolation.md) for the two-hour tail on 19 November.

## Pairing weather before computing the water

The [primary historical trial](changeforcing.md) changed the temperature of the air seen by the water. It left wind, cloud, inflows, hydraulics and the pre-launch water history unchanged. One component is an equal-weight mean of the three air cells, joined to local conditions by a correction that decays linearly over the first day. The other superposes daily weather changes on the mean local cycle from the prior week. Let `d` be the seven daily averages of local air minus their weekly mean. At launch compute

```text
r = clamp(sum(d[i] * d[i+1]) / sum(d[i]^2), 0, 1)    for i = 0..5
a = 0                                                  on the first day
a[t] = r * a[t-24h] + regional[t] - regional[t-24h]     thereafter
```

Use zero retention for a constant history. Each component is evaluated at the solver times and given half weight. The second uses three-hourly departure knots. The first joins the latest observed temperature at the quarter-hour time step. Limit the weekly mean dew point at each local time to the resulting air temperature. Recompute surface exchange, downstream temperature and the corresponding thermometer estimate in each run. The largest relative heat residual in [21 direct runs](changeforcing-checks.json) was below 0.000000004.

The original physical thermometer projection used one air field. The earlier two-member method averaged two **water estimates** after independent physical solutions. The new driver retains some of yesterday's forecast change and averages **air** before one water solution. Both differences matter. The [factorial comparison](changeevents.md) attributes 0.0179°C of the fresh ten-site improvement in temperature to retention and 0.0052°C to combining before solving, splitting their interaction equally. These are contrasts between particular simulations.

### Levels and changes are separate tests

Each entry is root mean square error in °C. A smaller number is better. Paired controls use the same dates, instruments and measurement times. The two cutoff settings change only the water observations supplied to the thermometer projection. At each cutoff, holding uses the last available reading.

| Thermometers and cutoff | Holding | Unadjusted channel under new air | Original point | Prior pair | New point | New error in 24-hour change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Six, fresh | 0.8469 | 0.7998 | 0.5282 | 0.5066 | 0.4877 | 0.2439 |
| Ten, fresh | 0.9832 | 0.9434 | 0.7036 | 0.6740 | 0.6510 | 0.3482 |
| Six, four hours late | 0.9403 | 0.7998 | 0.5474 | 0.5303 | 0.5139 | 0.2442 |
| Ten, four hours late | 1.0776 | 0.9434 | 0.7297 | 0.6986 | 0.6763 | 0.3477 |

- The fresh point estimate beat both its corresponding channel and holding on seven of seven launch averages at the earlier sites and six of seven at the added sites. It did so at five of six and ten of ten site averages. This compares a location-aware forecast with a model channel mean, and does not establish the accuracy of every location on a channel.
- For fresh inputs, days eight onward gave 0.5014 and 0.7426°C at the earlier and added gauges. Day 14 gave 0.5609 and 0.8127°C against 1.0771 and 1.2218°C for holding, with only partial final days. At the five added sites retained at every launch the earlier pair had 0.6926°C error and the new driver 0.6700°C.
- [Launch uncertainty](changeforcing-checks.json) is material. Resampling the seven starts gave central 95% intervals of −0.0372 to −0.0025°C and −0.0436 to −0.0049°C for fresh temperature error relative to the prior pair. For daily changes the corresponding intervals were −0.0104 to +0.0014°C and −0.0123 to +0.0004°C. Both include a loss. At six sites the fresh level contrast against the single-weather control also admitted a loss of up to 0.0058°C. The fresh ten-site advantage in levels reversed on 18 September, and its change advantage reversed on 18 September and 18 October. Some sites have only one launch.
- [Constrained reconstruction](changebalance.md) matched cumulative increments to an independent temperature trajectory under a pinned starting value. Its gains over the prior pair were too small to establish. [Changes in regional air weights](changeregime.md) offered no consistent replacement.
- [Missing donors](changesupply.md) did not reverse the mean improvements when dropping one at a time. Some estimates fell back when support became insufficient. [Adversarial reading perturbations](changebound.md) show how an error as small as 0.0063°C could in principle reverse the small initial change comparison at ten. [Separate bounds on the new result](changeinterval.md) gave 0.0810°C and 0.1136°C for fresh daily changes. These are constructed thresholds under the stated uncertainty model. They do not measure instrument precision.
- [Weather coverage](changecells.md) tested removing a western or inland forecast cell. The average air advantage survived all three omissions, with differences across starts. [Full water tests](changeregion.md) used the same omissions and retained all verification gauges. All three omissions retained the improvement in mean water temperature and daily changes at both cutoffs. With fresh water readings ten-site error ranged from 0.6489 to 0.6548°C for levels and 0.3480 to 0.3489°C for daily changes. The omission experiments do not authorize operating with missing cells.

The practical decision is to retain this candidate for independent testing. Do not change defaults. The air and water checks share the same weather dates, receipt evidence is incomplete and estimates of change are less robust than estimates of temperature.

### How much could observation timing matter?

[Trailing-response tests](changeresponse.md) use instantaneous simulated water, a trailing 15-minute or one-hour mean, and a truncated one-hour exponential response with a 15-minute time constant. For the interval means, integrate by trapezoids. Keep each recorded thermometer value at its own timestamp. The input arrays include history, so the code first selects the forecast-only clock, rejects any time mismatch and then requires an entire hour of simulated forecasts before each recorded sample. This leaves 50,189 and 17,976 matched temperatures and 45,941 and 16,566 changes. Every timing comparison uses that common subset. New error in daily changes at ten fresh gauges ranged from 0.3482 to 0.3484°C. The prior pair ranged from 0.3531 to 0.3533°C. None of these support assumptions reversed the mean advantage. No instrument response time was inferred.

### Timing the largest daily transition

For a more demanding [event test](changepeaks.md), form 24-hour changes at matching timestamps. Average changes within each occupied hour, then across occupied hours in each lead day. Require at least 18 matched hours per day and seven valid days per forecast. Use the earliest largest absolute change in each series. The timing score is the absolute difference in days. Report magnitude at the two respective peaks separately from the error on the day the observed change was largest. Holding has no predicted event time.

| Fresh point forecasts | Earlier six | Added ten |
| --- | ---: | ---: |
| Timing error for the prior pair, days | 3.62 | 2.74 |
| Timing error for the new estimate, days | 3.02 | 2.54 |
| New estimate within one day | 42.4% | 57.1% |
| New estimate with the correct sign on the observed day | 83.3% | 75.7% |
| Error in new peak magnitude, °C | 0.2715 | 0.3494 |
| Error in raw channel peak magnitude, °C | 0.2268 | 0.2896 |

These are equal-launch averages across 39 and 40 site and launch combinations, respectively. All averages are computed over the available gauges at each launch. The two measures of accuracy tell different stories. With fresh temperatures, raw channels placed their largest change 4.92 and 3.69 days away on average, yet estimated its magnitude more accurately. Restricting to the 17 larger events at the ten gauges, the original physical point estimated the peak date more accurately than the new one, 2.54 versus 2.93 days. The 0.5°C subset tests sensitivity to small events. It has no biological or instrumentation significance here. The largest observed event counts in the full evidence include all separately reported gauges. Of the 94 station and launch combinations, 79 showed their largest change as cooling, so direction alone is a weak indicator.

[Three physical alternatives](changewaves.md) kept more of the simulated channel's transitions. The first let the point-minus-channel correction move with a one-day exponential memory. Another weighted the channel by the size of net surface heat gain or loss relative to total heating and cooling over the past day, accounting for depth and building its weight over the first day. A third averaged the point-minus-channel correction over a trailing 25 hours. These are alternative estimates of what a thermometer might see. The underlying water and heat exchange are unchanged.

At the ten added fresh sites, the surface response reduced peak magnitude error from 0.3494 to 0.30545°C. But its timing miss increased from 2.54 to 2.60 days, error on the observed day rose from 0.4770 to 0.4841°C, and average error in paired daily changes rose from 0.3482 to 0.3538°C. Both other approaches also traded timing for magnitude. All three failed. The next test needs independent evidence of which thermal fronts arrive at the same time in the channel and at the instrument. A larger peak at the wrong time is not sufficient.

### Offline weather construction

[serial_air.py](serial_air.py) requires NumPy. Give `drive` an `Inputs` object containing complete quarter-hour local air and dew histories for the exact week through launch and three distinct local cells from one already released forecast with three-hourly knots. The caller must verify the underlying mapping, source ledgers, per-field units, declared sampling coverage and requested thermal support. For historical analysis only, `allow_unverified_archive=True` can record missing delivery times. It cannot override late delivery. The function returns only weather for a subsequent thermal calculation. It never issues a forecast. On `Unavailable`, retain the previously authorized forecast and record the reason. Do not fill an unsupported interval or silently drop a missing forecast cell. The [input check](changeissue.md) reproduced 9,344 quarter hours of forcing and exercised 126 refusal cases.

## Can the weather mechanism carry over to another year?

[Earlier inputs](../heat216_tidal_20261230/yearinputs.md) provide 142 consecutive development launches from 1 July to 19 November 2024 at 08 UTC. Each has a GEFS control from 20 hours before launch. The stored source objects predate the forecast cutoff. A single air point with three phases per day is available. For each of seven previous cycles use only its three already valid temperatures, 14, eight and two hours before its corresponding origin. This substitutes a forecast-derived proxy for the preceding local observations. It is an intentionally incomplete transfer to the earlier point-response setup. Leave the first six starts alone, then use the existing fitted response, eligible stations, controls and thermal memory. No parameter takes a value from the verifying temperatures. FPT and BDL never activate the air correction. They remain in the comparison as unchanged controls. The ten other gauges have 119 to 136 eligible starts each.

The earlier seasonal analysis pools matched station-days for daily-mean RMSE. It also reports matched hourly RMSE, exact 24-hour changes, absolute errors, signed bias, leads, station and month exclusions, and all 14 possible offsets for consecutive nonoverlapping two-week starts. There are 533,569 matched hours across 22,471 station-days and 486,057 matched changes. Periods overlap heavily across offsets.

| Model for daily means | Six river gauges | Six interior gauges |
| --- | ---: | ---: |
| Hold the latest reading | 1.4552 | 1.2821 |
| Original direct GEFS | 0.9764 | 0.9093 |
| Daily memory from the proxy | 1.0354 | 0.9642 |
| Earlier attenuation on entry | 0.9650 | 0.8951 |
| Daily memory with attenuation on entry | 1.0414 | 0.9682 |
| Hold the total anomaly constant | 0.9807 | 0.9138 |
| Hold each week's anomaly constant | 0.9782 | 0.9112 |
| Match the final modeled state | 0.9817 | 0.9153 |

The [earlier-year transfer](changeyear.md) and [different exposure timing](changestorage.md) both worsened error relative to their matched earlier controls. Daily-change RMSE with the direct response rose from 0.4327 to 0.4361°C in the rivers and from 0.3236 to 0.3263°C in the interior. Starting the first pulse immediately and removing memory were also weaker than direct. [Requiring identical mean forcing or final stored anomaly](changenormal.md) largely recovered the loss but remained worse than the original direct response in both groups. Keep the older controls. This is evidence against carrying the proposed transformation indiscriminately across input types. It cannot establish how 2024 would have performed with complete distributed weather, actual observed local air and the full thermal solver.

## Offline thermometer comparison

[offline.py](offline.py) with [terms.py](terms.py) and the earlier [thermal_point.py](../heat216_tidal_20261230/thermal_point.py) and [paired_point.py](../heat216_tidal_20261230/paired_point.py) needs only NumPy. Pass complete original, regional and daily-change scenarios to `calculate`. It returns the tested heat-capacity weighting of the two point predictions, corresponding simulated water, explicit missing receipts, issue status and times. Inputs have the same clock, water observations, geometry, solar field and hydraulics. Scenario-specific water temperature, heat loss, integrated flux and thermal donor increments may differ. Water and air trajectories and donor increments must have been generated independently of later observations. Each donor clock must agree across scenarios.

A missing weather field, unsupported run end, late sample or unknown cycle prevents an estimate. The decomposition requires three other channels. Historical mode alone accepts missing delivery receipts, still reporting the absent evidence. It has no publication mode. This interface reproduces an experiment that failed parts of its validation. An [archive check](check_capacity.py) recovered all 188 matched forecasts and required the explicit historical flag each time.

## How to read the evidence

Each of 24 experiments has a registration, script, matched results and arithmetic check. Read [the public comparison code](assess.py) for exact acceptance criteria. For water forecasts, the row order after the reading count is in the `methods` list. The six controls are unadjusted water, holding, rolling, single-weather physical, water from the two-weather mean and the paired reading. Each proposed reading then appears next to the corresponding water prediction. A water average refers to two separately computed channels unless the air was explicitly averaged before solving. The five additional, geographically screened sites are reported separately. They are distinct instruments on the same weather dates. Their location evidence and eligibility are documented in [the station survey](../heat216_tidal_20261230/newwater.md).

Temperature forecasts end at 334 hours in six runs and 332 hours on 19 November. Day 14 includes only available observations through those limits. The thermometer cutoff sensitivity delays the observations used in the point estimates. The archived hydraulic and forcing clocks do not change. The results have no complete proof of issue-time delivery and cannot establish comparative skill against an independently issued model.

The separate atmospheric tests use the [weather controls and measurement convention](../heat216_tidal_20261230/aircells.md). The average of the two air forecasts gives a different experiment from averaging the two predicted water temperatures. For each station the whole-period, first-day, days 2–7 and days 8–14 summaries require at least half of the scheduled knots in that interval. For daily signed regional errors, calculate the mean error across available stations, requiring at least two simultaneous reports at four or more knots that day. Calculate RMS across days in each launch then average launches. Public records preserve 30- and 15-minute matching and the earlier forecast digests. The station order is Sacramento, Stockton, Travis and Rush Ranch. Travis and Rush Ranch share a weather cell.

## Public numerical checks

From the repository root with Python 3.11 or later and assertions enabled, run the following. The checks recalculate summaries and verify controls against the earlier studies without access to raw measurements. The synthetic estimator tests require NumPy.

```sh
set -eu
Z=tools/validation/heat216_change_20261230
for audit in "$Z"/audit_*.py
do
    python -IB "$audit"
done
python -IB "$Z/check_serial.py"
python -IB "$Z/checks.py" Diagnostics.test_blend Diagnostics.test_components Diagnostics.test_receipt_limits Diagnostics.test_unsupported_clocks
```

## Authorized archive reconstruction

First reproduce the [earlier seven-clock archive](../heat216_tidal_20261230/README.md). Retain that environment, including the prior scratch directory U, earlier weather and hydraulic products, the private measurement archive and its exact digest, and the compatible native build. Leave U read-only. K is a separate empty private directory. Use the same Python and NumPy versions for byte comparisons. The solver batch uses up to three CPU cores and 6 GiB of memory on the restricted compute guest. Run these commands serially.

```sh
set -eu
Z="$PWD/tools/validation/heat216_change_20261230"
export PYTHONPATH="$Z:$PYTHONPATH" K
mkdir -p "$K"
python "$Z/checks.py"
for s in changedrops changeblend changecross changetanks changeair changeaccum changefront changecycle
do
    python "$Z/$s.py"
done
python "$Z/air_trial.py"
python "$Z/changeforcing.py"
python "$Z/check_capacity.py"
python "$Z/check_numerics.py"
python "$Z/check_peaks.py"
for s in changebalance changebound changeissue changesupply changeinterval changeevents changeregime changecells changeyear changestorage changenormal changeresponse changepeaks changewaves
do
    python "$Z/$s.py"
done
python "$Z/omission_trial.py"
python "$Z/changeregion.py"
for audit in "$Z"/audit_*.py
do
    id=$(basename "$audit" .py | cut -c7-)
    cmp "$K/$id.json" "$Z/$id.json"
    python -IB "$audit"
done
```

The validation work uses prior [Delta instrument and weather inputs](../heat216_tidal_20261230/README.md) and the [forecast source receipts](../delta_marine_air_20261230/sources.json). The knots are derived from [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) via [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The changes here include regional combinations, simulated transit, diurnal-cycle and persistence transformations, and paired station error summaries. No external access or refresh is part of this reconstruction.
