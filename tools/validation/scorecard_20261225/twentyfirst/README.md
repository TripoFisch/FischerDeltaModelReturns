# Where does the Atchafalaya water go?

The two branches of the lower river carry water to the Gulf. In six usable
seasonal periods, the gauges put **50.8%** of their combined daily flow
through Wax Lake on average. Sturgeon previously sent **27.1%** that way.
With the December 26 update it sends **41.3%**. The improvement still leaves
too little flow at Wax Lake and too much at Morgan City.

## Matched checks

All errors are root mean square errors. Lower is better. A percentage point
is the difference between two percentages. The comparison uses the same
observations for each pair of runs. These are replays with measured boundaries.
The separate [forecast scorecard](https://tripofisch.com/sturgeon/mississippi-atchafalaya/validation/?region=mississippi-atchafalaya)
checks forecasts that were actually published before the observations.

| Independent 2025–26 periods | Pairs | Before | Updated |
|---|---:|---:|---:|
| Daily Wax Lake share, percentage points | 83 days | 23.79 | 9.59 |
| Wax Lake discharge, m³/s | 7,893 | 1,756.3 | 707.4 |
| Morgan City discharge, m³/s | 7,893 | 1,546.0 | 773.6 |
| Sum of the two discharges, m³/s | 7,893 | 618.9 | 463.0 |
| Wax Lake water level, m | 7,953 | 0.515 | 0.313 |
| Morgan City water level, m | 8,004 | 0.468 | 0.245 |

We used January, April, July and October 2024 to select the shape, then ran
the same months in 2025 and 2026. October 2025 and January 2026 had only
322 and 20 simultaneous readings respectively, below the 75% minimum.
Other blocks covered January, April and July 2025 and April, July and October
2026. Both individual flows, levels and the split improved in every
included block. Combined flow error rose from 443.8 to 454.5 m³/s in July
2025 and from 422.4 to 434.2 in October 2026. Some USGS data are provisional.
Readings within a tide are correlated. The sample count does not measure
the number of independent events.

| Separate full-network regressions | Before | Updated |
|---|---:|---:|
| Three December 2026 weeks, daily share error in points | 23.62 | 8.35 |
| Same weeks, Wax Lake flow on 1,932 paired times, m³/s | 1,579.3 | 647.4 |
| Same weeks, Morgan City flow, m³/s | 681.8 | 424.8 |
| Same weeks, combined flow, m³/s | 1,914.1 | 799.0 |
| Dec 12–25 in one run after the publisher’s seven-day warm-up, share error in points | 23.13 | 8.42 |
| May 2011 flood, daily share error in points | 12.26 | 2.15 |

The weekly regressions repeat the earlier route audit with two days of
warm-up. Including the extra Wax readings where Morgan City was missing,
the [previous audit](../twentieth/README.md) comparison on all 2,016 Wax
readings is 1,580.5 to 644.9 m³/s. The continuous check overlaps the weekly
tests. It confirms the improvement with a longer warm-up.

### What the flood check can tell us

The May replay scored all 31 daily pairs. No May pair was flagged as estimated.
Share error fell from 15.14 to 3.14 points through May 13 and from 9.65 to
0.92 from May 14 onward. Over May as a whole, flow error fell from 2,391 to
715 m³/s at Wax Lake and from 1,073 to 958 at Morgan City.

**Morgan City is less accurate during the diversion.** From May 14, its
error rose from 778 to 1,235 m³/s. The replay omits the extra Mississippi
water entering the basin via the [Morganza Floodway](https://www.mvn.usace.army.mil/Missions/Mississippi-River-Flood-Control/2011-Flood-Fight/).
Both simulated branches carried too little water during that interval.
The main-stem flows and Bonnet Carré results stayed within 0.000001 m³/s
of the original. Lake levels differed by less than 0.000001 m. This check
does not establish that either structure works correctly during openings.

## What changed

* The repeated generic Wax section represented about 2,320 m² of water
  at +1 m NAVD88. The fitted section represents about 3,537 m². We paired
  cross-channel acoustic measurements with the mean gauge height on each
  field visit and applied the station's vertical datum. We took the median
  width and stage-adjusted hydraulic depth from 90 visits in 2015–21.
  The result is 194 m wide and 18.2 m deep on average at the reference
  elevation. The depth and width are survey estimates. The underwater
  cross-section shape and the distance over which it applies are approximations.
* The two reaches meet at that section. The [selected taper](selection.md)
  preserves the original outer ends and high banks. On 40 later visits
  area error fell from 1,512 to 285 m², and on eight 2026 visits from
  1,491 to 257 m². We [rejected the Morgan City substitution](scope.md)
  after it increased area error from 299 to 393 m². Its sections are unchanged.
* The previous start put a large river and storage basin at rest at sea
  level. The new [initialization](../../../../python/fdmr_plugins/open_network/initial.py)
  lets the ungated component named by `steady_from` reach steady flow at
  its first inflow and existing initial sea level. Its side pool begins
  at the junction level with zero exchange. The full time-dependent run
  retains the pool, tidal exchange, forcing and original clock. Other
  components keep the original start. There is no prescribed split.
* In 2024, geometry alone brought split error from 24.08 to 9.49 points.
  The new start alone gave 24.05 points. Its main benefit was reducing
  first-week total flow error with the new sections from 1,562 to 608 m³/s.
  With both changes the regular 2024 split error was 9.50 points.
  The largest fork imbalance in the later and December runs was below
  0.000001 m³/s. Instantaneous measurements farther down the arms do
  not have to add up to the inflow at the fork because both arms store water.

## Data and reproduction

[Simmesport inflow](https://waterdata.usgs.gov/monitoring-location/USGS-07381490/)
and the [Amerada Pass tide](https://tidesandcurrents.noaa.gov/stationhome.html?id=8764227)
drive the Atchafalaya component. [Calumet](https://waterdata.usgs.gov/monitoring-location/USGS-07381590/)
and [Morgan City](https://waterdata.usgs.gov/monitoring-location/USGS-07381600/)
are checks only. Stage uses the published gauge zero at each site. We match
quarter-hour flow readings exactly. The daily share divides the sum of Wax
flows by the sum of both flows at the same times. Require 72 of 96 pairs
per UTC day. Flood daily means use local daylight time. Neither model
grades nor the definition of a forecast changed.

The [criteria](protocol.md), [survey decision](scope.md) and [choice before
the later flow checks](selection.md) precede the [results](results.json)
in Git. Use this checkout with the original commit `a614481d` available
to Git, NumPy 2 and the project's Python bindings. Keep the input snapshot
outside the repository. It contains the [previous flood files](../twentieth/flood_inputs.json),
the same daily files for both outlet sites, the previous `gauge.zip`,
and the USGS channel measurements (`more/section<SITE>.json`) and field
measurements (`third/gauge<SITE>.json`) for each site. Seasonal records,
gauge metadata and water levels are under `inputs/`. Run `fetch.py inputs`
to obtain fresh seasonal records. Revised observations may change the
hashes. The runner checks the original flood inputs and December archive.
Check the other input hashes in the result before comparing reruns.

```sh
review=tools/validation/scorecard_20261225
export FDMR_EVIDENCE_ROOT=/path/to/unpacked/snapshot
export PYTHONPATH="python:$review:$review/twentieth"
python "$review/twentyfirst/benchmark.py" "$FDMR_EVIDENCE_ROOT/inputs" \
  "$FDMR_EVIDENCE_ROOT/gauge.zip" /tmp/outlet-results.json
```

The benchmark reconstructs the candidate from the baseline, requires it
to equal the published region files and checks placement of every gauge.
The original route audit is an exact snapshot check. Run that audit at
`a614481d` to reproduce the previous geometry.
