# Verification and sensitivity tests

## Measurement clocks, reporting gaps and coverage

Run the following from the study directory. The verification and restart scripts write separate files. Both the historical packages and ordinary forecast clock remain unmodified.

```sh
python -B clock_audit.py audit
for c in $CASES; do python -Bu clock_trial_bay.py "$c"; done
python -B clock_audit.py lag early late smooth
python -B availability.py
python -B postcheck.py
python -B postscore.py
```

Only the public event query in `postcheck.py` needs network access. CDEC returns rows identified by station and conductivity sensor number. Apply the current JSON reader's UTC conversion, units, sentinel and plausible range checks before the existing spike screen. The stored [receipts](recovered.json) include the exact response hashes. The public provider may revise data. If exact inputs are unavailable, use the private archive or label later checks as revisions. At the last issue the old prediction, the held reading and all original records take precedence. The later frozen package and the public data can supply missing verification only. The broader mask is used as a veto. It cannot create a new hold at a site missing when issued.

The synthetic clock challenge retains the intersection of verification times at the nominal, one-hour-earlier and one-hour-later interpretation on summer dates. The issued-state challenge removes the final hour at all sites, then tests a summer relabel or a two-position average. It uses only the 25-hour pre-issue input. The two winter challenges use the identical embargo. In the score table the primary benchmark stays at the true last reading at the issue. A separate embargoed hold uses the original six-hour eligibility window with the last hour masked.

The [separate timestamp investigation](../../../docs/lab-notebook/entries/montezuma-cdec-clock-20261229.json) compares deliveries from the two CDEC interfaces. The Sacramento gauge comparisons in this study do not justify a clock correction.

## Pairing and evidence

```sh
python -B region_review.py shoreline fixed zero north partial opposite baseline flat ordered fade
python -B region_review.py cutoff fixed unmoved lag early late smooth
python -B execution.py shoreline zero north partial opposite baseline flat ordered fade
python -B execution.py cutoff unmoved lag early late smooth
python -B new_stations.py firstgroup north partial opposite flat ordered fade lag early late smooth
python -B mouth_widths.py
```

Use the earlier 53-file QUAL receipt check. The three development starts with comparable DSM2 QUAL series are October 3, October 18 and November 2. Comparisons are station by start on the same clock and same measured quantity. Scores on eight nominal records are provided, with Emmaton kept apart owing to sampling support and Port Chicago and Prisoners Point omitted in the more restrictive five-site set. These are reconstructed histories using later external forcing. The five-day comparison is a slice through those cases, with no claim of a published five-day DSM2 service.

Station tables use µS/cm for conductivity, m³/s for discharge and hours for elapsed time unless labeled differently. Use at least 24 paired observations. Compare an equal-weight mean of station-start RMSEs in measured units separately from mean or median percentage change, which give more weight to relative differences at fresh sites. Held-reading comparisons have their own availability mask. The broad table includes the whole, first two days, days 3–5, 6–10 and 11–14, second week and day 14. The veto count is for station-start-periods, many overlapping. A passing screen only invites more checks. It never promotes a negative control or overrides missing physical support. Arrays and their exact intermediate checksums remain in private research storage where redistribution of source data is not authorized.
