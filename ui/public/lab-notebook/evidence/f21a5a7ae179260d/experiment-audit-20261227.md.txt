# Sturgeon experiment and publication audit · 27 December 2026 UTC

The last notebook commit before this work was `f3093038` on December 25.
Its 2.1.0 page points to review 18. The preceding import, `51db67e0` on
December 18, is the earlier boundary. We inspected the 122 commits between
that import and `59105ac4`, including 57 after the release page. The archive
had 153 public records. This pass adds 125 pages, including three new audits.
The historical pages identify their reconstruction date separately. A report
committed after a test cannot prove what was chosen before it.

## Where the evidence is

The [public notebook](https://tripofisch.com/sturgeon/lab-notebook/) carries
the pages, machine-readable records and byte-matched supporting files.
The [working rules](../../AGENTS.md) describe how to continue.
The revision column names the report or implementation, which may differ
from the exact executable used during testing.

| Work | Revisions | Stable notebook identifiers |
| --- | --- | --- |
| Offshore markers, bank registration, crossing direction, recovery | f5f1d9a3, 5e61f383, a7d7deaf | tidal-registration, river-joins, cosumnes-retry |
| First 18 field reviews | fbffe74e through f0cf79d7 | field-01 through field-18, one page per subject, 74 in total |
| Fairway footprint, forecast timers | b5e30ebd | newark-storage, forecast-schedule |
| Release review and package | 351bd629, afc0af14 | routing-precision, runtime-seams, viewer-playback |
| Forecast evidence | 19ed4b51, ad969ef3, b37cc673 | forecast-eligibility |
| Mapped loops and forecast clocks | 09721bf2 | channel-walks, issue-clock |
| Wax Lake and Morgan City | dc17e783, 8a1c9792, 244dfdd9 | wax-lake-start, wax-lake-vintage, morganza-diversion, high-flow-fork |
| Source selection and gauge mapping | fe97c25f, 2f6e58bb | delta-publication, montezuma-gauge |
| Marsh salt, South Delta and tidal flushing | 0b9dcf6d, efca4396, d22d7b4f, 8da553a4 | rush-ranch-inventory, south-delta-start, railroad-cut-split, mallard-approach, marsh-mixing, middle-river-banks, rush-ranch-return, railroad-cut-drainage |
| Regional starts and junction tests | 66a4048d, b475c8b2 | delta-connected-start, mallard-tidal-day, junction-121-pulse, grizzly-shoals, delta-bends |
| Martinez inlet and locked forward issue | 2f9b8298 | martinez-inlet, martinez-frozen |
| Grizzly Bay, lower river, Mossdale, Sutter | ee2af563 | grizzly-start, lower-river-start, mossdale-inflow, miner-roughness |
| Old River, Sutter and rejected alternatives | 6462665e, 1d25d902, 59105ac4 | old-river-start, sutter-fork, old-river-budget, sutter-common |
| Survey rule checks, water at fish sites, optical screening, flood storage | 51db67e0 archive | sturgeon-net-effort, fish-seasonality, green-sturgeon-range, white-sturgeon-season, survey-water, survey-bloom-classes, satellite-glint, island-storage |
| Measurement coverage, completed 14-day cohorts and the visitor view | this audit | issued-horizons, complete-fortnight, report-card-audit |

Review 19 has no tracked study report or protocol under that number.
Do not infer an experiment from a folder name. The [review directory](../../tools/validation/scorecard_20261225/)
contains 30 reports counting its own README. Every report and retained
protocol and selection file in the series now has at least one direct notebook
link. The new test in [test_lab_notebook.py](../../python/tests/test_lab_notebook.py)
checks for an omitted study, in addition to the existing builder's checks
of individual records, page links and checksums.

## What still needs attention

- **Open forecasts.** Four legacy December 6 salinity pages still report
  work in progress. The fixed carrier stopped at 317 hours. Preserve that
  cutoff, locate the final observed samples and distinguish the original
  verification from later revisions. The December 27 Martinez test is a
  different frozen issue. Its last target is January 1, 2027 at 03:00 UTC,
  before any allowance for delayed feeds.
- **Older files.** Checking direct evidence paths at revision 59105ac4
  initially found 32 of 174 top-level validation items without a direct link.
  After adding six earlier folders, the following still need classification.
  A utility or an alternative path for the same report need not represent
  another experiment. This is an inventory, not a claim of missing decisions.
- **Physical coverage.** Delta temperature and sediment are unavailable in
  the published Sturgeon solution. The Bay and offshore currents depend on
  NOAA. Water quality at surveyed fish locations, fish occurrence, catch per
  effort and issued fishing forecasts answer different questions.
- **Forecast horizon.** Retain dated weather and operations inputs and
  their native forecast limits. Separate repeated forcing from new information.
  The 14-day comparison here uses issued runs. There is no permission to
  substitute observed future forcings into an earlier issue.
- **Previously selected changes.** Deployment by request, a corrected
  instrument location, software repairs, historical reconstructions and
  competitive forecast validation are recorded separately. A historical
  rollout does not acquire a retrospective scientific pass.

Remaining validation items by filename or folder, including utility scripts

```text
backfill_history.py  backtrace  bay_crossings.py  channel_hinge  checks.toml
experiments  flooded_ground  hindcasts  history  land_drains  long_reruns
marsh_storage  maryland_dye  recent_rainfall  results_file.py  rhine_dye
river_budget  rotterdam_saltwedge_harbours_c2  salinity_boundary_observations
salt_wedge  snapshot.py  solver  spill_crosscheck  storm_inflow  transport
virtual_gauges
```

The older quality directory also had 19 of 33 files without direct paths
before this pass. Some are figures and cross-cutting plans. The release
code review is now explicitly cited. Check [the open issue plan](open-issue-attack-plan.md)
and [the longer quality review](whole-system-attack-plan.md) alongside the
[coverage inventory](../lab-notebook/coverage.json) before treating an area as complete.

## How to repeat the checks

Run the notebook builder in check mode, the notebook tests and the [daily
forecast checks](../../tools/validation/forecast_horizons/README.md). In the
website checkout run the site build and Node tests. Open each region in
Chrome and Edge, expand each short test and day table, and check the gauge
ranges. Require 278 underlying station rows, 154 day rows including explicit
gaps and 39 full station records. Verify that the release page holds the
seven development steps. Test the published HTML, Markdown and notebook
independently. These counts identify the December 27 snapshot only.
