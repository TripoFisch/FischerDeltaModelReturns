# River operations, salinity initialization and forecast coverage

**Follow-up:** [covered water budgets, tributary timing and three independent
salinity windows](river-budget-and-salinity-events.md) extend these checks on
the new compute server. The April follow-up uses stricter missing-data support;
its paired case scores must be compared within that experiment, not subtracted
from this earlier table.

The December 3, 2026 checks show useful gains in river timing and salinity
initialization. They also identify why a complete, calibrated fourteen-day
forecast is still out of reach. These are three different experiments:

| Experiment | Inputs and verification | What it can establish |
|---|---|---|
| April 8 release pulse and April 20–25 storm | Measured future Keswick releases and tributaries; downstream mainstem observations withheld from independent predictions | River routing skill conditional on known upstream inputs |
| November 19 salinity initialization | Identical own-solver hydraulics and archived forcing in both branches; eight EC stations withheld | Benefit of one initial analysis over the available 332 hours |
| November 19 HEFS archive replay | Native ensemble flow traces, archived source timing and later gauge observations | Flow forecast scores and actual support; not a complete joint weather/operations forecast |

![Bend hydrographs, downstream flow errors and own-water salinity error by lead day](river-forecast-validation.png)

*The April and November panels have different inputs and targets. Panel A
shows the release-only external timing comparator, the existing release lag,
and that existing lag with tributaries. Panel B uses identical target samples
across predictors within each gauge/window. Panel C averages absolute relative
errors of paired daily-mean EC; its last bin is only 20 hours. No solute
travel time is inferred from a discharge crest.*

## River: a better pulse, an incomplete downstream budget

The April test uses actual measured releases rather than the announced schedule.
Channel fits precede April 1, and baselines use the 72 hours before the April 8
origin. No timing coefficient was fitted to these outcomes. The November-built
static river line is explicitly post-event geography, so this is a
**perfect-operations hindcast**, not an archived issued forecast.

| Gauge | Pulse RMSE: persistence → release + tributaries, m³/s | Storm RMSE: persistence → release + tributaries, m³/s | Storm route NSE | Pulse / storm pairs |
|---|---:|---:|---:|---:|
| Bend | 112.21 → 20.55 | 80.39 → 14.67 | 0.798 | 960 / 576 |
| Colusa | 108.62 → 33.08 | 126.69 → 59.50 | 0.327 | 960 / 576 |
| Wilkins | 119.57 → 29.81 | 130.18 → 61.71 | 0.296 | 959 / 576 |
| Verona | 319.00 → 85.28 | 322.10 → 97.16 | −0.288 | 871 / 510 |
| Freeport | 459.95 → 69.29 | 473.31 → 104.70 | −0.061 | 960 / 557 |

The large improvement over persistence does not settle downstream physics:
negative storm NSE at Verona and Freeport means the route is worse than that
window's observed mean. Estimated Verona observations are excluded even when
the overall record is approved. The separately scored USGS tidally filtered
Freeport target gives RMSE 47.43 and 89.97 m³/s in the pulse and storm; the
unfiltered reconstruction is excluded from that comparison.

At Bend, the existing 14.09-hour release lag gives pulse RMSE 21.15 m³/s and a
crest seven hours late. The independent historical
[CDFW/PSMFC table, Appendix E](https://data.sacriver.org/assets/06942155460a79991fdf1b57f641b1b4/application/pdf/FINAL_Dewatered_Redds_and_Juvenile_Stranding_report_2016-17_as_of_10-04-17.pdf#page=49)
places the Keswick gauge to approximately Bend at 7 h 50 min. That comparator
gives RMSE 18.11 and a crest 0.75 hours late, but its half-excess recession is
23.16 hours early. Improving the crest delay does not reproduce the tail.
Recession means the first post-crest crossing of half the series' own peak
excess above its baseline; censored or unidentified events remain undefined.

Doubling 8,639 future downstream observations leaves all 21 independent
prediction trajectories unchanged. The current all-gauge reconstruction
changes, as expected: its small errors measure reconstruction fidelity.
Halving element length changes independent-route RMSE by less than
0.00045 m³/s and lag by less than 0.71 seconds. This is sensitivity of the
lag calculation, not convergence of a dynamic river solver.

The route still omits attenuation, backwater and floodplain storage. Lower
Feather FSB already contains Yuba; Bear enters below it. FSB's 34.220 km to
the Sacramento is provisionally treated as zero transit, leaving a timing
uncertainty. Diversions, returns, Colusa Basin Drain, minor tributaries and
storage exchanges do not yet close a water budget. A nearly flat tidal
area–flow fit at Freeport does not supply credible kinematic wave speed;
[USACE routing guidance](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/channel-flow/applicability-and-limitations-of-channel-routing-models)
describes the backwater limitations of this approximation. A pressure wave
and a contaminant have different travel and spreading mechanisms.

See the [operations methods](../../tools/validation/river_operations/README.md),
[scores](../../tools/validation/river_operations/results/20260408-operations.json),
[causality check](../../tools/validation/river_operations/results/20260408-causality.json)
and [resolution check](../../tools/validation/river_operations/results/20260408-resolution.json).

## Salinity: substantial early gains, little protection at the tail

The expanded own-water case has 484 nodes, 553 channels, ten tidal pools and
3,099 flooded-ground cells. Both branches share water, forcing and their saved
free state; only one receives the initial analysis. There are 34 usable
analysis gauges and eight withheld verification stations, giving 111 paired
station-day bins. The November 19 12:00 UTC origin ends December 3 08:00 UTC:
**332 hours, with a final 20-hour bin**.

Initialization reduces mean held-out relative error by 56.8% on day 1, 61.4%
on day 2 and 47.3% on day 7. Daily-mean MAE falls from 172.0 to 47.4 µS/cm at
Old River at Bacon Island, 114.1 to 44.6 at Middle River and 75.6 to 36.0 at
Prisoners Point. Seven of eight stations improve in aggregate. Port Chicago
slightly worsens, from 1594.5 to 1601.1 µS/cm. Only two stations improve in
the final bin, whose mean error reduction is 4.4%. An improved initial state
cannot remove later boundary and forcing errors.

Pre-analysis branch states agree, and replaying this same origin reproduces
the saved predictions and budgets. That is reproducibility, not another
independent event. Both flooded-ground blocks stayed dry; active floodplain
exchange still needs observational validation. Budget quantities labelled
salt in older fields are an EC-volume proxy in µS/cm·m³, not kilograms of salt.
Historical observation receipt times and some archived forcing inputs remain
unavailable. Production assimilation remains disabled.

See the [own-water method and limits](../../tools/validation/assimilation/README.md#expanded-own-water-forecast-3-december-2026),
[full result](../../tools/validation/assimilation/own-forecast-origin-results.json)
and [station scores](../../tools/validation/assimilation/own-forecast-origin-stations.csv).

## HEFS: usable archived traces, insufficient full-horizon inputs

The November 19 issue contains 44 native trace positions. Their historical-year
identity is unresolved because the source index and current provider document
disagree; positional identity does not establish a link to weather members.
Upper has hourly support to +720 hours, Lower only to +264. The routed Delta
handoff ends at +252 hours, with scored routed gauge maxima of +228 to +264.
There is no collocated handoff verification gauge in this experiment.

Raw ensemble CRPS beats persistence at Bend, 34.73 versus 89.81 m³/s, but is
worse at the other four gauges. Central 80% interval coverage is 35.8–59.9%
over the scored native windows. These are one-issue results, not a calibration
assessment across many events. The Upper sites have all 24 nominal day-14
outcomes; Lower has no day-14 forecasts. Repeating its terminal value would
not create that missing forecast evidence.

Archive source modification time is the availability proxy; the first local
fetch occurred after the outcome window. Full-horizon Keswick operations,
regulated American River releases and documented member-linked meteorological
forcing are still missing. The existing routed comparator also uses downstream
forecasts, so it cannot establish causal upstream routing skill. The stable
horizon and score evidence is in the [HEFS report](../../tools/validation/hefs_sacramento/README.md)
and [saved readiness inventory](../../tools/validation/hefs_sacramento/results/2026111912-readiness.json).

## What to do next

1. Close the river's operational inputs and route tributaries from their actual
   gauges. Constrain channel and storage geometry with observations, then test
   a dynamic river extension against release and storm cases. Validate solute
   arrival distributions and tails separately with tracer evidence.
2. Obtain archived, full-horizon regulated releases and meteorological forcings
   with documented member linkage. Keep source availability, missing hours and
   partial verification explicit before claiming a joint fourteen-day forecast.
3. Pursue [#223](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/223)
   by moving assimilation configuration from DSM2 mapping to reach channels
   and the driver. Running this archive on own water does not complete that
   generalization. Use [#214](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/214)
   for a separately identified initialized live model beside the free run,
   after broader skill evidence; this check does not close either issue.
4. Continue [#132](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/132):
   independent forecast origins, multiple years of flow/stage/EC/temperature,
   active floodplain cases, particle dispersion checks and outside expert
   review. One release event and one archived forecast origin cannot establish
   general forecast reliability.

## Reproduce the figure

With NumPy and Matplotlib installed, from the repository root:

```sh
python tools/validation/river_operations/plot_results.py \
  /path/to/phase2-operations/final-1000 \
  tools/validation/assimilation/own-forecast-origin-results.json \
  docs/quality/river-forecast-validation.png
```

The first directory contains `results.json` and `trajectories.npz` from the
operations run. The plot reads saved artifacts only, records their SHA-256
hashes in PNG metadata, and converts zero-based JSON lead days to days 1–14.
It neither fetches inputs nor changes a production model or database.
