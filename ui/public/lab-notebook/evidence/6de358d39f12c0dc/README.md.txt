# Can a station check its own salt forecast?

These two studies use only preceding conductivity readings as forecast
inputs. Neither trial uses later hydraulic forcing. Historical readings can
include corrections that were unavailable on the date. We cannot infer
the accuracy of actual issued forecasts from this archive.

## What changes

The first trial uses the earlier lag and guarded echo average as the
predicted tide. It tests the common contrast across up to three recent
tidal days, the fixed and sliding timing checks, a correction to the
interdecile range and a conservative agreement between the lag and echo
components. No separate opening level is added.

The [second trial](../salt_prior_test_20261230/plan.json) asks the
station to test its own prediction seven days before each simulated
launch. The field called weektest applies the moving correction if both
errors fell in that earlier week. Halves requires lower squared error
in **both halves**. Fraction fits a bounded least-squares weight. Outside
uses the common adjustment only when all three ranges support a change
in the same direction. Missing older history disables the corresponding
test. An earlier start can have just 15 days left before this extra
split, so the older echo is less well supported than at the main starts.

## Reading the reports

In compare.txt the original estimate comes first, followed by the
alternatives in the order above. Values give RMSE/MAE in µS/cm.
Parentheses count large losses above 5% relative to the original estimate
and wins over holding. Dense scores require 80% of the relevant quarters.
The final day of November 19 has 80 possible quarters. Scores use an
equal weight per station and start. Rows at the foot of each report
give QUAL, holding, the original estimate and the alternatives with
wins against QUAL. The 15-match sensitivity excludes Port Chicago and
Prisoners Point. Agencies and models can have different inputs.

The earlier starts overlap previous historical windows. The nested
forecasts serve as a local check only. They do not create new independent
seasons or any new public forecasts.

## Reproduction

Follow the [delivery study](../salt_phase_delivery_20261230/README.md)
environment, including the transfer and original station archives.
Use fresh scratch directories. The first and second predictors must run
before their graders in separate processes.

```sh
SS=tools/validation/salt_station_phase_20261230
SP=tools/validation/salt_prior_test_20261230
export PYTHONPATH="$PWD/$SP:$PWD/$SS:$PYTHONPATH"
mkdir -p "$L/salt"/{station,prior}
python "$SS/station_shape.py" forecast "$L/salt/station"
cmp "$SS/receipts.json" "$L/salt/station/receipts.json"
python "$SP/pretest.py" forecast "$L/salt/station" "$L/salt/prior"
cmp "$SP/receipts.json" "$L/salt/prior/receipts.json"
python "$SS/station_shape.py" grade "$L/salt/station" >"$L/salt/station/report.txt"
python "$SP/pretest.py" grade "$L/salt/prior" >"$L/salt/prior/report.txt"
python "$SS/compare_station.py" "$L/salt/station" >"$L/salt/station/compare.txt"
python "$SP/compare_prior.py" "$L/salt/prior" >"$L/salt/prior/compare.txt"
for f in compare.txt comparison.json matched.csv groups.json stations.csv report.txt; do
  cmp "$SS/$f" "$L/salt/station/$f"
  cmp "$SP/$f" "$L/salt/prior/$f"
done
python -m pytest -q "$SP/test_pretest.py" "$SS/test_station_shape.py" "$SD/test_delivery_phase.py" "$SG/test_phase_trust.py" "$SR/test_transfer.py" "$SF/test_front.py" "$SALT/test_delivery.py"
```

All 31 tests passed. Both studies reproduced all saved scores and
forecast hashes on a second run. Replacing the whole internal test week
with an extreme value changed no predictions made before that week.
