# A separate conductivity test for the next 336 hours

The [first four-station study](../canal_pump_views_20261231/README.md) and its forecasts remain unchanged. A new sensor-based estimate at Banks is sealed separately. No scores are available at registration.

* The 31 December 00:15 UTC Delta issue supplied the modeled means of channels 82, 217 and 232. The nominal regional clock was 01:15 UTC. The carrier was assembled at 02:23 UTC.
* By 05:01:35 UTC we had captured 25 valid hourly [CLC readings](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=CLC) from 30 December 00 UTC through 31 December 00 UTC. All were before the Delta issue. This is a supplement for the later 06 UTC start. The inlet readings were collected after the earlier regional issue and cannot be attributed to it.
* The mean inlet discrepancy was −49.04 µS/cm. Apply it to both eligible Banks locations after verifying each water departure follows the preceding source clock. The [locked predictions](sealed.json) were produced at 05:01:45 UTC before any target. They cover 31 December 2026 07 UTC through 14 January 2027 06 UTC.
* Use exactly the original locked [HBP](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HBP) ledger, first valid readings and time windows. The five controls are Sturgeon channels, the original DSM2-fed canal, Sturgeon forebay water, holding the last measured Banks reading and the constant CLC mean. A like-for-like comparison is limited to exported canal water. Differences in source measurements preclude a matched-input full solver ranking.
* Require all elapsed hours through the end of the issue, 269 paired readings, lower RMS and absolute bias and a majority of better days with at least 18 pairs, against every control at both segments. The two segments see the same instrument. One date cannot establish superiority.

Before scoring, generate a fresh verification directory with the original pump study. Never edit or reissue the earlier predictions. The final exercise uses synthetic observations only to verify coverage boundaries and reject impossible vintages.

```sh
study=tools/validation/canal_banks_holdout_20261231
export PYTHONPATH=python
python "$study/supplement.py" verify "$parent" "$cycle" "$inlet" "$trial"
python "$study/exercise.py" "$parent" "$cycle" "$inlet" "$trial"
python "$study/supplement.py" score "$parent" "$trial" "$verification" "$new_report"
```
