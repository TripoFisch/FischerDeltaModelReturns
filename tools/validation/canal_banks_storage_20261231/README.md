# Can measured initial water and modeled turnover beat holding steady?

[Previous work](../canal_banks_gate_20261231/README.md) used the offset at the entrance to Clifton Court Forebay. This experiment instead starts from conductance measured at Banks and replaces that initial water over the modeled inflow and export history. **None of eight estimates using only the earlier measurements beat all the simple controls.** The later check with observed future inlet water is a diagnostic of where the remaining errors could originate.

## Forecast-style reconstruction

The six earlier salt histories cover 19 August, 3 September, 3 October, 18 October, 2 November and 19 November 2026. HBP represents the initial water with either the latest accepted value or its preceding 25-hour mean. CLC represents the gate inflow with its corresponding mean or a repeating 25-hour pattern. These choices represent separate hypotheses. There are no fitted delays or weights.

The [DWR monitoring network](https://water.ca.gov/Programs/State-Water-Project/Operations-and-Maintenance/Water-Quality/Continuous-Monitoring-Stations) distinguishes both stations. The one- and two-stage storage trials represent mixed water and delayed transmission. Neither resolves the [observed circulation and drifter paths](https://repositories.cdlib.org/uc/item/4q82g2bz). The outlet instrument is a proxy for starting storage, with a downstream canal delay of its own.

For each five-minute interval the operator moves a passive indicator of salt with the admitted volume. It retains the signed transfer between equal-volume stages, absorbs the prescribed volume change and removes water at the exit concentration. Other incoming water starts at the initial reading. The positive gate admission and earlier material are never counted twice. The fixed-inlet case reproduces the earlier unit response to within 10⁻⁹ µS/cm. The summed absolute balance error was below 3 parts in 10¹³ relative to the scale of the initial or incoming tracer. This is a numerical balance of a linear conductance indicator. Salinity and electrical conductance are not identical.

Every primary estimate uses 1,948 matched historical readings. The table reports RMS error in µS/cm. See [all estimates](prediction.json) for both sampling positions, each earlier start, eligible counts and comparison gates. Historical downloads can contain revisions.

| Initial water | Inlet history | One stage | Two stages |
| --- | --- | ---: | ---: |
| Last Banks value | Fixed mean | 40.02 | 40.06 |
| Last Banks value | Repeat prior cycle | 42.32 | 42.01 |
| Banks mean | Fixed mean | 39.81 | 39.76 |
| Banks mean | Repeat prior cycle | 42.03 | 41.63 |

The best overall estimate in this exploratory set used the prior mean at both stations and two mixed stages. It reduced RMS error substantially relative to the earlier numerical correction at 65.12. Holding the latest pump reading still did better at 38.00. The two-stage estimate won only three starts and 44 of 82 sufficiently observed daily blocks. It beat the last reading in the first two lead ranges and lost in the last two.

| Hours ahead | Two-stage estimate | Last pump reading |
| --- | ---: | ---: |
| 1–24 | 12.93 | 22.80 |
| 25–120 | 33.72 | 35.72 |
| 121–168 | 33.07 | 29.54 |
| 169–336 | 45.72 | 42.18 |

The exposure clock and forecast lead use different quantities. Only post-issue water reaching the target via the existing canal clock can score, so very early coverage changes with the pump rate.

## Separate diagnostic using later CLC measurements

Only after sealing and scoring the estimates above did we acquire the [historical inlet measurements](diagnostic.json). Their future values would be unknown when forecasting. Interpolation across a gap longer than two hours is forbidden. A gap that intersects admission ends that run. The August replay consequently retains only 114 pairs and misses the 80% eligibility criterion. Five other starts qualify.

Over 1,615 eligible pairs the one-stage replay starting from the Banks mean gave 33.14 µS/cm versus 40.05 when holding. It won four of five starts and 54 of 68 daily blocks, but the signed bias was +1.26 compared with −0.04. Thus even with the future inlet known it failed the full decision rule. Predicting changes in the inlet appears worthwhile. These numbers cannot establish forecast skill.

## Reproduce

With NumPy available, run the fixtures and report checks from the repository root.

```sh
study=tools/validation/canal_banks_storage_20261231
python "$study/checks.py"
```

For numerical recovery use the private archives and environment described in the [seasonal trial](../canal_banks_seasons_20261231/README.md). The directory called sealed contains the original forecast arrays and the private HBP captures. The gate directory contains the registered CLC and HBP starting measurements and earlier transfer controls. The transit directory contains the saved forecasts, the later CLC responses and their diagnostic only. Regenerate sealed comparisons against retained source files in a new output directory.

```sh
export PYTHONPATH=python OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for report in prediction diagnostic
do
  python "$study/transit.py" score "$sealed" "$gate" "$transit/$report" "$new/$report.json"
  cmp "$new/$report.json" "$study/$report.json"
done
```

To rerun the numerical estimates use a new directory for the chosen mode. Omit the observed argument for the initial forecast trials. Only the diagnostic may receive the archived subsequent CLC data. A new seal has a different time.

```sh
mkdir "$out"
for day in aug19 sep03 oct03 oct18 nov02 nov19
do
  python "$study/transit.py" predict "$salt" "$sealed" "$gate" "$out" --key "$day"
done
python "$study/transit.py" seal "$sealed" "$gate" "$out"
python "$study/transit.py" score "$sealed" "$gate" "$out" "$new/experiment.json"
```
