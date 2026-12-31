# What information reaches Banks from the gates?

A second sensor helps identify an error in the supply of salt to Banks. It does not yet make the forecast competitive. Over the six [historical starts](../canal_banks_seasons_20261231/README.md), subtracting the previous tidal cycle’s local error from the channel prediction lowered conductance RMSE from 111.61 to 65.12 µS/cm. Simply holding the last Banks reading yielded **38.00 µS/cm**. Keep the original solver controls and investigate why the longer-term dynamics drift.

## Two instruments and one physical path

The [DWR station inventory](https://water.ca.gov/Programs/State-Water-Project/Operations-and-Maintenance/Water-Quality/Continuous-Monitoring-Stations) lists [CLC at Clifton Court](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=CLC) and [HBP at Banks](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HBP). CLC is about 350 m from the modeled junction 72. It is a local sample and can see water retained behind gates. HBP is the target on the separate intake route. Both sites report conductance and temperature.

The [DWR gate study](https://resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_5_MSS_CCF_Study_ADA.pdf#page=13) describes intermittent intake and flow across the forebay to the fish screens and Banks. [MacWilliams and Gross](https://repositories.cdlib.org/uc/item/4q82g2bz) modeled a wide range of residence times and compared field measurements and drifters. This motivated testing distributed mixing and delayed transmission. We did not use their simulations as a numerical control or assume two uniform tanks represent the actual circulation.

## Model sensitivity

1. Compare the last 25 complete hourly CLC observations strictly before each historical start with the modeled mean of the three connected channels at those hours. Average observed minus modeled conductance or temperature. Repeat with weights from the positive modeled admission volume in each preceding hour. Require 18 valid hours and, for volume weighting, at least six admitting hours covering 80% of admitted water. The volume test cannot use 2 November because just three salt and four thermal hours qualify.
2. Transfer the difference directly to the future channel supply or pass a unit correction through one or two mixed stages of the archived forebay. Each storage calculation starts 25 hours before the issue with no anomaly. Assume the inferred mean difference applies to newly admitted gate water through the remainder of the forecast. Other inflows carry zero anomaly. The hydraulic series, pumping, original concentration solution and canal travel stay fixed.
3. The implicit calculation transfers the concentration of the actual donor with each signed volume. In the two-stage case each stage holds half of the prescribed volume. The connecting flow equals gate volume minus the first stage’s storage gain. The completion flow removes the last stage’s concentration. Every balance uses the recorded volume change. Both stage counts conserve passive anomaly to a relative summed residual below 10⁻⁹ with no inferred extra water. This diagnostic is a response to a concentration perturbation. It does not conserve the mass of an altered basin forecast or recalculate atmospheric exchange.
4. Compare all six branches against both pre-existing controls on each branch’s own eligible hours, keeping the September miss and all omissions. Use both HBP segments. The [source receipts and branch hashes](proof.json) were saved before the paired comparisons. Earlier HBP controls were already known. The exercise is exploratory.

| Method, time weighted | Conductance RMS in µS/cm | Temperature RMS in °C |
| --- | ---: | ---: |
| Connected channels | 111.61 | 1.965 |
| Forebay alone | 129.42 | 1.951 |
| Direct adjustment | 65.12 | 1.845 |
| One mixing stage | 79.70 | 1.953 |
| Two mixing stages | 84.62 | 1.922 |

The primary direct estimate matched 1,948 hours, improving conductance in five of six starts and 66 of 82 daily blocks. Bias fell from +71.62 to +9.71 µS/cm. On 3 September it worsened from 34.01 to 50.80. The temperature gain failed the fall test, including 18 October when RMS rose from 0.942 to 2.546 °C. No branch passed both variables. See [all comparisons](scores.json). The volume-weighted direct result of 64.16 µS/cm uses only 1,635 hours and cannot be compared directly with the full time-weighted row.

## Simpler controls

After the first comparison we registered a separate test against holding the last HBP reading, the previous 25-hour HBP mean and the previous 25-hour CLC mean. Each start had a valid HBP reading one hour before issue. No observed Banks value was used in the modeled adjustment. The [full results](simple.json) retain both positions.

| Hours ahead | Corrected channels | Uncorrected channels | Last Banks reading | Banks mean | Inlet mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1–24 | 16.42 | 82.02 | 22.80 | 14.30 | 20.79 |
| 25–120 | 42.02 | 113.13 | 35.72 | 34.76 | 39.44 |
| 121–168 | 50.84 | 110.34 | 29.54 | 35.56 | 45.90 |
| 169–336 | 80.35 | 113.16 | 42.18 | 46.19 | 54.43 |
| All matched hours | 65.12 | 111.61 | 38.00 | 40.63 | 48.11 |

Errors are RMS in µS/cm. The direct estimate beat the last reading in only one start and 24 of 82 daily blocks. The later discrepancy grows even after addressing the initial level. A different storage and incoming-water treatment needs to beat these controls.

## Reproduction

Run the aggregate audit and numerical fixtures. Keep the archived 31 December holdout separate.

```sh
study=tools/validation/canal_banks_gate_20261231
python -I "$study/audit.py"
python "$study/checks.py"
```

To repeat the full experiment use the private solver archives and frozen numerical run from the [earlier checks](../canal_banks_seasons_20261231/README.md), the retained pre-issue CLC observations and the earlier HBP controls. Use an empty directory for new branches. A fresh receipt will have a new timestamp. Reuse the original sealed branches to reproduce exact scores. The original parent starts are already development cases. Later CDEC revisions are possible.

```sh
export PYTHONPATH=python OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=2
mkdir "$new"
for day in aug19 sep03 oct03 oct18 nov02 nov19 seal
do
  python "$study/inlet.py" "$day" "$salt" "$thermal" "$sealed" "$gate/CLC" "$new"
done
python "$study/evidence.py" "$sealed" "$sealed/CDEC-01" "$gate/branches" "$new/scores.json"
python "$study/simple.py" compare "$sealed" "$gate/CLC" "$gate/HBP-prior" "$new/simple.json"
cmp "$new/scores.json" "$study/scores.json"
cmp "$new/simple.json" "$study/simple.json"
```
