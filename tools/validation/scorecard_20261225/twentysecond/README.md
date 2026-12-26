# Wax Lake and the 2011 Morganza opening

Sturgeon still sends too little of the Atchafalaya through Wax Lake.
In five new periods the gauges put **50.6%** of the combined flow there.
The [first outlet update](../twentyfirst/README.md) put **41.3%** there on
these dates. The revised channel puts **44.7%** there. The average Wax Lake
deficit fell from 731 to 499 m³/s. We also restored the water that entered
the basin through the Morganza Floodway in 2011.

Both changes passed the [decision rules](protocol.md). These replays use
historical boundary readings. [Issued forecasts](https://tripofisch.com/sturgeon/mississippi-atchafalaya/validation/?region=mississippi-atchafalaya)
are scored separately as observations arrive. The replay provides no
comparison with another forecasting model.

## Recent river conditions

Each row compares the same observations. The numbers are root mean square
errors, so smaller is better. For each UTC day with at least 72 paired
quarter hours, divide Wax Lake flow summed over those times by the combined
flow at the same times. Average those daily shares to get the percentages above.

| Test | Observations | First update | Revised |
|---|---:|---:|---:|
| Daily Wax Lake share, percentage points | 70 days | 9.47 | 6.13 |
| Wax Lake flow, m³/s | 6,636 | 825.8 | 586.2 |
| Morgan City flow, m³/s | 6,636 | 845.4 | 613.9 |
| Combined flow, m³/s | 6,636 | 727.3 | 651.0 |
| Wax Lake level, m | 6,640 | 0.329 | 0.223 |
| Morgan City level, m | 6,716 | 0.235 | 0.168 |

We ran the [first choice](selection.md) against February, May, August and
November in 2025 and 2026. The [550 m trial](modern.json) failed. Combined
flow error grew 8.8% and the longer December run missed Morgan City by 31%
more. Those months became development data. We [fixed the revised design](second.md)
before using March, June and September in 2025 and 2026. September 2025
had only 900 of 1,344 possible pairs, below the 75% threshold. Both outlets
and the split improved in every usable new period. Combined flow got worse
in both June periods.

In the [full results](final.json), `blind` is the table above. Share error
fell from 9.59 to 6.24 points in the first six usable periods (`old`) and
9.11 to 5.77 in the next eight (`new`). The first set still excludes October
2025 and January 2026 for coverage. The 2024 periods (`screen`) informed the
design. For the three December weeks and the continuous December check,
share error fell from 8.35 to 5.11 and 8.42 to 5.30. Morgan City flow error
rose from 425 to 434 and 459 to 477 m³/s, within the 5% limit.

### Why the split changed

- USGS field measurements from 25 visits in 2022–23 give Wax Lake a median
  width of 195.68 m and an equivalent depth of 19.23 m at +1 m NAVD88.
  The previous depth was 18.22 m. Section area errors fell from 345 to
  150 m² on 15 later visits and from 257 to 144 m² on eight visits in 2026.
- The single downstream reach stands in for [several distributaries](https://agupubs.onlinelibrary.wiley.com/doi/10.1002/jgrf.20123).
  Its effective width increases gradually to 350 m at the reference level.
- The upper basin counted about 4,500 m of width as active below ordinary
  water levels as well as modelling separate swamp storage. We narrowed
  that core to about 1,150 m and increased depth by a factor of 4^(3/5)
  about +1 m to roughly preserve wide-channel conveyance there. The
  floodplain engages from +4 to +5 m. This approximates the [regional
  overbank scale](https://www.hec.usace.army.mil/sustainablerivers/publications/docs/Atchafalaya%20-%20Environmental%20flows%20workshop%20report.pdf#page=10).
  [Separate channel and overbank conveyances](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS_6.0_Reference_Manual.pdf#page=28)
  keep the newly wet banks from abruptly slowing the deep channel.
  The terminal and floodplain widths are estimates. The lower basin,
  side storage, Morgan City sections and roughness stay fixed. The solver
  determines the split without either outlet gauge as a boundary.

Runs starting on or after 1 January 2024 UTC use these sections throughout.
Earlier runs keep the previous estimates. Neither set is a 2011 survey.
Applying the new geometry to the 2011 flood raised Wax Lake error to
754 m³/s, a reason to keep the surveys separate.

## Morganza

The [operation record](../../../../regions/mississippi-atchafalaya/morganza_2011.csv)
uses revised discharge estimates from [USACE Table 10](https://usace.contentdm.oclc.org/digital/api/collection/p266001coll1/id/3661/download#page=62)
through June 7, then the [district log](https://www.mvn.usace.army.mil/Missions/Mississippi-River-Flood-Control/Morganza-Floodway-Overview/Morganza%20Floodway/)
from June 8 through July 7, including forebay drainage. Daily entries take
effect at midnight CDT. Each rate holds until the next change. The record
ends at zero on July 8 after the [final gate closure](https://www.mvn.usace.army.mil/Media/News-Releases/Article/474055/corps-to-close-final-gate-at-morganza-floodway/).
Future operations need their own records. High river stages alone never
open the floodway in the model.

The structure lies upstream of the Baton Rouge boundary. The river there
already reflects the diversion. We add water only at `morganza-in` on
the receiving side. A high-flow pulse took about four days on average
to pass through the existing network. We allowed one more day to reach
it, based on [floodplain travel estimates](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2013JG002477).
This is an approximation. The [replay](event.json) includes zero and
four days of extra travel. Four days helped Wax Lake more while worsening
Morgan City.

| Daily mean flow error, May 14–June 29, 2011 | Without diversion | With diversion |
|---|---:|---:|
| Wax Lake, m³/s | 745 | 326 |
| Morgan City, m³/s | 1,128 | 716 |
| Combined, m³/s | 1,769 | 833 |
| Daily share, percentage points | 2.26 | 2.33 |

These are 45 paired days in local time. Adding June 26–27 with estimated
values gives 47 days and combined errors of 1,731 and 815 m³/s. During
May 14–31 the combined error fell from 2,031 to 1,198 m³/s. May share
error rose from 2.15 to 2.19 points. The June combined error fell from
1,569 to 447 m³/s. Over the entire operations record the five-minute
inputs delivered all 6.802 billion m³ to the basin. First arrival was
May 15 at 21:00 UTC. The full network replay left earlier flows, the
Mississippi main stem and gate flows unchanged. The largest imbalance
at the receiving junction was below 0.000001 m³/s.

## Reproduce the comparisons

Use the [previous snapshot layout and dependencies](../twentyfirst/README.md)
with the `extra/` responses listed by SHA-256 in `final.json`. To fetch
newer copies run `extra.py PATH/extra`. Provisional data can change.
Keep commits `a614481d` and `46415202` available to Git for the controls.
From the repository root, with `FDMR_EVIDENCE_ROOT` set to the snapshot,
run the following commands.

```sh
review=tools/validation/scorecard_20261225
export PYTHONPATH="python:$review:$review/twentieth:$review/twentyfirst"
p=$review/twentysecond
d=$FDMR_EVIDENCE_ROOT
python "$p/modern.py" "$d/inputs" "$d/extra" "$d/gauge.zip" /tmp/modern.json
python "$p/check.py" "$d/inputs" "$d/extra" "$d/gauge.zip" /tmp/final.json
python "$p/event.py" "$d/inputs" "$d/extra" /tmp/event.json
```

`check.py` also verifies the published section tables and paired samples.
`event.py` checks the independent forcing against the deployed configuration,
then tests conservation, the other branches and the flood decision rules.
