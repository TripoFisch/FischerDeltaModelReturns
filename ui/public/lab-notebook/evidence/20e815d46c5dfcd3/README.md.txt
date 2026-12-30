# A useful tide clock still fails the wider river check

Every new latest measurement received within the previously open panels was eligible for a decision. No alert was required. A forecast carries the most recent measurement forward or adds a median change observed around the same phase in up to four earlier tidal days. The restricted version requires recurring three-hour movements. The selective version also requires the previous strong-shift trigger. Unavailable historical context falls back to hold.

## Freeport over the following measured hours

Each value is RMSE in m³/s over the stated interval after a decision. Every row uses the same subsequent observations for all four methods, with overlapping targets intentionally counted at each eligible update.

| Reporting | Hours | Decisions | Fresh hold | Phase change | Repeating only | Strong swings only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Uniform 15 min | 1 | 9,365 | 37.43 | 19.48 | 31.47 | 37.30 |
| Uniform 15 min | 6 | 9,229 | 110.55 | 47.82 | 78.95 | 109.94 |
| Uniform 15 min | 12 | 9,061 | 117.20 | 54.44 | 78.97 | 115.96 |
| Surviving stamps | 1 | 319 | 98.67 | 46.52 | 74.97 | 98.05 |
| Surviving stamps | 6 | 310 | 157.75 | 67.52 | 98.73 | 153.68 |
| Surviving stamps | 12 | 298 | 152.75 | 75.67 | 95.23 | 147.48 |

The 319 surviving one-hour decisions were limited to the November 19 start. The unrestricted analogue improved Freeport RMSE in all seven simulated starts at each duration. For example, with 15-minute latency, 7,371 of the 9,365 one-hour decisions improved and 1,994 worsened. Mean absolute error fell from 28.06 to 13.34 m³/s. The windows are overlapping comparisons of point discharges, separate from a full Delta boundary replay.

## Transfer failure

The unrestricted case worsened the one-hour metric beyond tolerance at 21 gauge keys on the uniform clock and 15 under the surviving writes. The repeating-only version kept all sites within tolerance under a uniform 15-minute delay, yet failed for one gauge on the surviving one-hour clock, two on six hours and five on twelve. Restricting the change to strong swings protected the controls but improved too little at Freeport. Every proposed broad rule failed. No current issue method or score was changed.

The results include raw and paired absolute errors, squared errors, wins, losses, update support and paired targets by station, reporting scenario, horizon and group by start. The [unmodified one-hour calculation](../budget216_flags_20261230/README.md) is checked independently for all gauge keys.

## Reproduction

Use the [preceding setup](../budget216_phase_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AT=$V/budget216_rolling_20261230
export PYTHONPATH="$PWD/$AT:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AT/check_rolling.py"
python -B "$AT/rolling_flow.py" "$REF" "$OUT/rolling.json"
cmp "$AT/results.json" "$OUT/rolling.json"
~~~
