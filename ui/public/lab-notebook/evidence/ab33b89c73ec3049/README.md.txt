# Salt forecasts during changing tides

Use this as a check on which part of the salt signal to investigate in the hydraulic model. The estimates move gauge values only. They do not add or remove salt from simulated water. The reported wins belong to this retrospective test, never to the official scorecard.

## Reproduction

Use the clean environment from the adjacent delta_tide_age_20261231 study and include both study directories on PYTHONPATH. The locked inputs consist of its forecast.jsonl, the same historical Bay ledger and the 31 December 00 UTC verification snapshot. Run these commands in this directory with a new output location.

```
python -m pytest -q test_trust_delta.py
python lock_trust.py STORE/ledger/sf-bay-delta.sqlite PREVIOUS/forecast.jsonl NEW
python score_trust.py STORE NEW
```

The first script reopens only the launch archive, independently verifies each stored trajectory and history, writes the new proposals, and seals the output. The second verifies the SHA-256 and requires agreement with both published forecasts in 350 station-day checks. The public coverage file is a JSON array of audit rows. The seal identifies the original line-delimited rows. Neither carries measured concentrations.

## Interpretation

* **amplitude** tests only how much the tide rises and falls. **envelope** limits drift to a random walk consistent with the latest local background. **trust** blends the prior damped estimate toward issued predictions where those predictions already agree with the expected level relative to gauge variability. **combined** applies all three assumptions. The amplitude factor and confidence use only observations already available when the run started. The numerical trajectory comes from the actual publication.
* **full** includes the first 14 days. **d14** isolates day 14. **late** and **latest** refer to separate three-day and one-day checks in the plan. Exact-time panels use only coincident times. The all view retains the original forecast where a measurement or a fit is missing. The eligible view supplies a valid held-reading control. Older starts have a last measurement more than six hours old and no older than one principal lunar semidiurnal period.
* Look at the station rows as well as the network median of station root mean square errors. Each mean absolute error in the network table weights all matched readings equally. Conductivity uses µS/cm. Salinity uses PSU. A false entry in checks.csv identifies a specific failed comparison. Focus applies only to conductivity.
* At MDM the combined estimate gave a day-14 bias of −39.37 µS/cm and at VCU it gave −46.70. Keeping the former damped trend gave −16.10 and −3.40 respectively. Limiting background drift too strongly can miss a real sustained rise. At ANH the three-day bias was similar to the issued value yet the root mean square error increased. A future test needs to distinguish excursion timing from mean levels there.
