# Testing mapped turns under different initial salt states

Use the six archived issues and late verification checks in [the base study](reproduce.md) and the [compound replay](compound-replay.md). In the companion bay_montezuma_20261229 study, reconstruct pressure-coefficients.json and the bend and base monitors, including their unmodified pre-launch time axis. Keep the same generated geometry. See the [DWR gauge inventory](https://www.water.ca.gov/-/media/DWR-Website/Web-Pages/Library/Modeling-And-Analysis/Files/Modeling-and-Analysis-PDFs/2022-Bay-Delta-Annual-Report.pdf#page=44) for NSL, Montezuma Slough at National Steel. Times are sampled only on the original 15-minute measurement clock. The 5-minute simulation traces remain in scratch.

```sh
for c in $CASES; do
  for s in straight curve gentle; do python -B curves.py "$c" "$s"; done
done
for s in curve gentle; do
  a=$(for id in zero inverse levelmean penhalf joinweek joinhalf joinpart joinmed pathmix; do printf ' %s%s' "$s" "$id"; done)
  score "together" water "$a"
  COMPARE="zero" python -B region_review.py "local" water $a
  python -B execution.py "local" $a
  python -B new_stations.py "local" $a
  python -B compound_audit.py "$s" $a
  python -B western_scores.py "together" "$s"
done
python -B curvature_tide.py
```

In this study, straight means the standard resistance, including the original channel shapes. Curve adds the turn loss in the independent seven-channel experiment on 511, 512, 513, 515, 516, 517 and 522. Gentle uses half that added energy slope by interpolating squared roughness. All three retain identical startup masks. The comparisons against a changed hydraulic baseline isolate the salt-only change. The inverse calculation is frozen on the original water. It does not learn from the altered water or later observations.

Raw and centered errors in curvature-tide.csv are in feet for stage, m³/s for discharge. Phase error uses the difference from the reference tide at CSE. A negative bias is an underprediction. The six starts are equally weighted. Keep the full November record. The companion map study also examines sensitivity to reducing vertices, joining nodes and changing survey sampling. Its original derived resistance should not be assigned to synthetic connecting lines.
