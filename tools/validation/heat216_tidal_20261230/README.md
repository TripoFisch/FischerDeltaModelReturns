# Testing water temperature away from the original gauges

These historical experiments separate the temperature of a modeled reach from the reading at one instrument. The atmosphere tests repeat the water calculation. The other forecast trials estimate what a thermometer would see without changing any water or heat. No operational forecast or default changes here.

## What transferred?

All errors below are root mean square errors in °C. Calculate one per gauge and launch, then give each gauge equal weight within each launch and each launch equal weight. A joint win means lower error than **both** holding the latest available reading and the unaltered channel simulation on the same readings.

| Gauge group and input age | Holding | Channel | Prior rolling estimate | Solar and tide average | Joint wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Six earlier, fresh | 0.847 | 0.816 | 0.531 | 0.528 | 6/7 |
| Ten added, fresh | 0.983 | 0.979 | 0.723 | 0.704 | 5/7 |
| Six earlier, four hours late | 0.940 | 0.816 | 0.539 | 0.547 | 6/7 |
| Ten added, four hours late | 1.078 | 0.979 | 0.742 | 0.730 | 5/7 |
| Old River at Bacon Island, fresh | 0.856 | 0.846 | 0.503 | 0.501 | 6/7 |

The [matched comparisons](physicalclock-checks.json) cover 50,345 readings at six earlier gauges and 18,031 at ten more. Five of the ten reported on every launch. All ten reported on the final launch. The full-participation five went from 0.734 to 0.715°C with fresh reports. A positive subgroup check is useful for research. The older gauges lost with delayed reports, and repeated testing on the same launches can exaggerate apparent improvements.

The [independent site screen](newwater.md) locked the site geography before scoring temperatures. Five additional sites with 12,884 readings were considered separately. Only Old River at Bacon Island had all seven launches. Its point estimate used its own pre-issue reading and thermal history, without adding the gauge to the donor set. Two marsh sites had three launches and two northern sites only one. Nearby coordinate uncertainty, especially at the marshes, limits interpretation. The additional sites are independent of the original six-donor fit, but share weather and dates. The older-year checks use a different statistical water model.

The [decision rules](design.md) distinguish timestamps and availability. Historical intervals end at 334 hours on six starts and 332 hours on 19 November. A day-14 value refers to the available tail only. No extra weather or readings were fabricated. The four-hour trial delays the thermometer information used by the point estimate, leaving the retrospective hydraulic and water-temperature runs on their original clocks. Actual receipt of all inputs at issue time remains unproved. Neither these estimates nor the repeated 2024 forecasts provide a timing-matched comparison to another forecast service.

## What changed with a different air forecast?

The [two-member forecast](airsplit.md) averages the predicted thermometer readings from separate water calculations. One uses the regional average of three weather cells. The other applies the forecast daily change to the recent local air cycle. Average the corresponding **water** predictions separately to obtain a comparison on the same weather. This leaves each heat budget intact.

| Thermometers | Matched water | Point estimate with two air inputs | Days 8–14 | Partial day 14 | Joint wins by launch | Joint wins by gauge |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Six earlier, fresh | 0.801 | 0.507 | 0.525 | 0.580 | 7/7 | 5/6 |
| Ten added, fresh | 0.948 | 0.674 | 0.769 | 0.834 | 6/7 | 10/10 |
| Six earlier, four hours late | 0.801 | 0.530 | 0.528 | 0.575 | 6/7 | 5/6 |
| Ten added, four hours late | 0.948 | 0.699 | 0.782 | 0.836 | 5/7 | 8/10 |

The [portable calculation](pairshadow.md) reproduced the prior comparisons. It lowered error versus the original solar and tide estimate even with any one donor omitted. At the ten newer gauges with fresh inputs, the error in 24-hour changes increased slightly from 0.3522 to 0.3531°C. At Old River, fresh full-window error fell from 0.501 to 0.487°C even as joint wins fell from six to four. [Separating fast and slow responses](routeshape.md) changed the mean full-window errors by less than 0.001°C.

The [whole-launch resampling](pairshadow-checks.json) gives a central 95% range for the change relative to the original solar and tide forecast of −0.058 to +0.015°C for the six and −0.064 to +0.005°C for the ten with fresh inputs. Both include zero. With four-hour delays at the first six, omitting one launch can reverse the benefit over the prior rolling method. The two-input option remains an offline candidate. A new season and actual delivery times are needed.

[paired_point.py](paired_point.py) takes two complete scenarios built with [thermal_point.py](thermal_point.py). It requires the same issue, forcing support, thermometer data, hydraulics, geometry and donor clocks. Only the water temperatures, net heat exchange, heat-loss derivatives and modelled donor increments may differ. It refuses missing or incompatible inputs and carries both fallback statuses, missing receipts and the same-air water average. Its [replay test](check_pair.py) reproduced all 1,316 paired thermometer errors including the twelve explicitly labeled fallbacks.

## How the thermal estimate works

[thermal_point.py](thermal_point.py) is an isolated NumPy function. It receives the issued model arrays, eligible history and already-generated donor increments. It never opens the archive or chooses a gauge by name. Inputs are in SI units with seconds in UTC and degrees Celsius. Channel order is from designated upstream to downstream. A positive model flow follows that orientation, which can differ from a geographic ebb.

1. Retain the forecast bulk water temperature. Use the mapped position of the instrument to interpolate between discharges at the two channel ends. Convert discharge to bulk velocity by dividing by channel volume per unit length. Treat deviations in water volume as a proxy for tidal height.
2. Maintain a local solar heating signal driven by solar power minus its trailing 24-hour average. Use actual modeled depth and day-long thermal relaxation. Unlike a simple sinusoid, this can respond to a specific modeled cloudy day.
3. Fit the prior week twice, with a level, trend, sunlight response and volume fluctuations, once including velocity and once without. Equalize the influence of occupied hours. Carry the mean of both fitted changes relative to the last observation. Discard the fitted intercept and trend. Restrict physical features to their prior ranges.
4. Borrow median changes in slow forecast temperature from at least three other channels and retain the original thermal memory. Relax the point anomaly toward modeled water during negative net energy over the prior 24 forecast hours, using the first forecast day at shorter leads.
5. Refuse uncertain timestamps, missing atmospheric forcing or support gaps. If there are too few independent donors, report a labeled fallback using only the change in modeled temperature. A missing delivery receipt raises an error unless the caller explicitly requests historical reconstruction. The returned status remains offline in both cases.

The caller supplies lawful model inputs at one issue, validated observations through the declared cutoff, conservative receipt bounds, and the forecast time grid and increments of each donor. These are the slow forecast increments from [the earlier donor calculation](../heat216_weather_20261230/clockgrid.py). A receipt must cover all contributing data, including prior sensor history. Blank measurement slots use NaN. See [the adapter](physicalshadow.py) and [synthetic tests](check_shadow.py). The portable calculation reproduces 1,316 forecasts including 12 fallbacks and declines 2,914 invalid test cases. No missing meteorology is inferred or synthesized on the fly.

## Reading the experiments

- [Geography](newwater.md), [five sensors](tidalreach.md) and [section samples](sectiontide.md) test the same modeled water at other sites. Use [the weaker launches](weaklaunch.md) to distinguish a daily-cycle mismatch from persistent bias.
- [Historical timing](yearinputs.md), [component transfer](yearsignal.md), [weather impulse](yearpulse.md), [all start offsets](yearrobust.md) and [cycle-only transfer](yearcycle.md) check 142 daily 2024 launches at six interior and six river or boundary gauges. The day of arrival helped a secondary air-weighting option but failed the all-month check. The [moving-water follow-up](pulsepath.md) also recorded losses. The 2024 scores pool daily-mean errors at eligible site-days. Hourly errors are separate. Overlapping 14-day windows cannot be regarded as independent launches.
- [Movement](tideflow.md), [solar inertia](heatdelay.md), [joint exposure](jointlag.md), [delays](jointclock.md), [starting point](timeanchor.md), [recent predictability](phaseproof.md), [effective heat capacity](activeheat.md) and [separate response times](splitlayer.md) distinguish local exposure from thermal memory.
- [Omitted feeds](physicalclock.md), [calibration sensitivity](physicalbias.md) and [the portable estimator](physicalshadow.md) assess uncertainty. The ±0.1°C shifts are scenarios, with a common shift in historical inputs and verification at each affected instrument. They do not supply a manufacturer specification or cover time-varying faults.
- [Daily error coherence](coherentbias.md) and [heat error](energybias.md) use later measurements to diagnose earlier misses. These comparisons cannot contribute to a prediction. Air temperature errors showed substantially stronger relationships with water error than cloud or dew point at the measured airports.
- [Moisture](moisture.md) and [donor response](moistpoint.md) did not support a different humidity input. [Regional air](aircells.md), [replayed water](regionalheat.md) and [point estimates](regionalpoint.md) distinguish an improvement in air accuracy from the much smaller change in water. [Paired water](pairedair.md) compares against water forced by the identical air trajectory. [Alternate air scenarios](airsplit.md) combine forecast outputs, without averaging solver states.

## Public verification

Each named study has a registered plan, a Python reconstruction, a compact JSON record, a Python audit and a checks JSON. The audits verify aggregate arithmetic, support, identities and available cross-experiment consistency checks using the saved evidence. Full recomputation of the original errors requires the authorized archives.

```sh
set -eu
Z=tools/validation/heat216_tidal_20261230
for f in "$Z"/audit_*.py
do
    python -IB "$f"
done
# The standalone synthetic checks also require NumPy.
python -IB "$Z/check_shadow.py"
python -IB "$Z/check_pair.py"
```

## Archive reconstruction

Start at the repository root with the native module, scientific dependencies and read-only stores from [the earlier weather replays](../heat216_weather_20261230/README.md). Keep their W, X, REF, T and BASETHERM. WX is the completed private output of that study, including forcing/all. T must contain the earlier matched temperatures and the [2024 reconstruction](../heat216_margin_20261230/README.md). X also needs the already frozen marineair fields and wind joins. OPTICS_MAP is the verified DWR geometry archive. No network, station refresh, retrospective forecast replacement or additional years are required. U is a new empty scratch directory outside the repository.

Run each command in an isolated process. The archived studies contain modules with the same short names. When running on the compute guest use the normal restricted research job with up to three CPU cores and 6 GiB memory. Run the two atmospheric batches sequentially.

```sh
set -eu
export W X REF T BASETHERM WX OPTICS_MAP U
mkdir -p "$U"
V="$PWD/tools/validation"
Z="$V/heat216_tidal_20261230"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
BASE_PATH="$PWD/python:$PYTHONPATH"
export PYTHONPATH="$BASE_PATH"
for name in heat216_margin delta_heat_mud delta_quality_paths delta_thermal_memory delta_sky_heat delta_travel_heat delta_water_tags delta_light delta_temp_cycles delta_heat_sources delta_heat_flux delta_heat_influence delta_heat_renewal delta_heat_change delta_heat_events delta_heat_pulses delta_heat_upstream delta_heat_origins delta_heat_branches heat216_optics heat216_residence heat216_weather heat216_tidal
do
    export PYTHONPATH="$V/$(printf '%s' "$name")_20261230:$PYTHONPATH"
done
python "$Z/checks.py"
python "$Z/newwater.py"
python "$Z/replay_sites.py"
python "$Z/tidalreach.py"
PYTHONPATH="$Z:$V/bay_hybrid_20261228:$V/bay_seasonal_heat_20261228:$V/bay_thermal_year_20261227:$V/heat216_margin_20261230:$BASE_PATH" python "$Z/yearinputs.py"
for study in yearsignal yearpulse yearrobust yearcycle pulsepath sectiontide weaklaunch tideflow heatdelay jointlag jointclock timeanchor phaseproof activeheat splitlayer coherentbias physicalclock physicalbias physicalshadow energybias aircells
do
    python "$Z/$study.py"
done
python "$Z/moisture_runs.py"
python "$Z/moisture.py"
python "$Z/moistpoint.py"
python "$Z/regionalheat.py" run
for study in regionalheat regionalpoint pairedair airsplit pairshadow routeshape
do
    python "$Z/$study.py"
done
python "$Z/check_pair.py" --archive
for audit in "$Z"/audit_*.py
do
    candidate=$(basename "$audit" .py)
    study=$(printf '%s' "$candidate" | cut -c7-)
    cmp "$U/$study.json" "$Z/$study.json"
    python -IB "$audit"
done
```

Use identical libraries, precision and native builds for byte comparisons. The standalone implementation includes no compiled kernels. Very small differences across linear algebra releases require separate numerical review. The paired evidence keeps every candidate on the original station mask.

The geometry control uses the earlier [DWR maps](../delta_turner_maps_20261230/map.json). The measured controls use the earlier screened water and weather archives, with units and source checks in [the instrument methods](../delta_thermal_memory_20261230/memory.py) and [the meteorology study](../delta_marine_air_20261230/README.md). Regional forecasts derive from [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), using [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) through the prior extracts. See the [original spatial extraction record](../delta_marine_air_20261230/sources.json) for request locations, run times and hashes. The air fields here are transformed into regional averages, weather differences and paired temperature diagnostics.
