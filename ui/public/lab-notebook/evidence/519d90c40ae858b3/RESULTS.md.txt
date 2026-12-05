# Matched raw QUAL, primary conductivity and Emmaton representation

**December 4 follow-up qualification:** the subsequent primary-source audit
found different endpoint observation operators. QUAL's downstream channel
output returns its final channel parcel; our `Transport.at(channel, length)`
returns the mixed junction value. The scores below remain valid comparisons
of the published output paths, but matching channel/distance and timestamps
does not isolate numerical transport error. Do not assign the full extra
Emmaton amplitude error to advection or dispersion. The separately frozen
[Emmaton experiment](../emmaton_transport/README.md) tests resolution and
endpoint sampling without moving observations or changing model state.
This qualification changes no score, raw evidence or original experiment.

Our transport is close to this recovered DSM2 QUAL run, but it has not surpassed
it broadly. Raw QUAL has lower aggregate daily-mean error in the first three
cases. Our own-water path has a small absolute-error advantage in the storm,
while its relative error is worse in all four cases and 24 of 32 station-event
absolute daily MAEs are worse. No production model or boundary was changed.

The new actionable finding is the Martinez ingestion pipeline: the existing
hourly conductivity filter and gap fill reproduce all 671 compared October hourly stamps on common support
to DSS precision. November retains 57 unexplained hourly residuals. This calls
for a separately declared, duration-aware quality-control comparison, not an
unconditional replacement of every rejected point.

## Comparison validity

The recovered raw QUAL SHA256 is
`0f9a29d1b8d36550eb7ac2bee583dc7019237a424d77c848dc619bca5b023e1c`.
Its original log identifies DSM2-QUAL v8.5.1, the historical HYDRO path, the
August 4 08:00 UTC start, zero initial EC and normal completion. All 21 scalars,
376 node concentration sources, one reservoir source and 179 output rows match
our frozen closure, with relocated forcing files checked by byte hash. All 55
HYDRO datasets match the original package; the sole permitted difference is
operating-rule FILE relocation. All eight channel locations and collocated
output aliases match. DSS status, count, EC units and instantaneous 15-minute
sampling passed. The log's SZIP diagnostics did not prevent the completed DSS
output, whose requested records are explicitly checked.

This supports a matched implementation comparison against that particular raw
QUAL run on archived HYDRO. The own-water contrast also changes geometry,
transfer and recent hydraulic history, so it is not an isolated hydraulic-solver
comparison. Every case is reused, including `reserved_oct18`; forcing is known,
observations are latest-revised, and these are not as-issued forecasts or a
claim about all DSM2 studies. The old geometry and depth-averaged assumptions
remain explicit.

## Model-only matched daily means

Values are aggregate absolute error of accepted station-day means, uS/cm.
Every branch uses exactly the same station/time mask. At least 48 of 96 common
quarter-hours are required per day. This metric is distinct from raw tidal RMSE.

| Window | Raw QUAL | Our transport / HYDRO | Our own-water path | Own minus QUAL | Own relative error / QUAL |
|---|---:|---:|---:|---:|---:|
| oct03 | 815.651 | 827.395 | 827.922 | +12.272 | 30.956% / 29.925% |
| reserved_oct18 | 583.687 | 590.360 | 591.128 | +7.442 | 15.192% / 14.463% |
| nov02 | 600.738 | 609.992 | 610.151 | +9.413 | 23.059% / 22.355% |
| storm_nov17 | 529.647 | 526.888 | 523.133 | -6.514 | 18.062% / 17.479% |

The model-only masks contain 10,661; 10,646; 10,629; and 10,519 observations
across the eight stations, respectively. Each first-three case has 112 accepted
station-days; the storm has 110. The same two Bacon Island storm days lack the
required 48 readings. None was filled to obtain a score.

All 32 station-event comparisons are retained below. Negative own-minus-QUAL
means improvement; positive means harm. There are eight improvements and 24
harms. On archived HYDRO, our transport improves nine and worsens 23.

| Window | Station | QUAL | Our / HYDRO | Own water | Own minus QUAL |
|---|---|---:|---:|---:|---:|
| oct03 | Old R at Bacon Island | 179.53 | 189.81 | 190.74 | +11.21 |
| oct03 | Middle R at Middle River | 51.82 | 54.26 | 54.35 | +2.53 |
| oct03 | San Joaquin R at Prisoners Point | 26.05 | 30.42 | 30.56 | +4.51 |
| oct03 | Sacramento R at Port Chicago | 2530.95 | 2531.11 | 2532.36 | +1.41 |
| oct03 | Sacramento R at Collinsville | 874.91 | 879.66 | 879.40 | +4.49 |
| oct03 | Sacramento R at Emmaton | 919.38 | 931.95 | 930.80 | +11.42 |
| oct03 | San Joaquin R at Antioch | 1514.92 | 1549.09 | 1550.15 | +35.23 |
| oct03 | San Joaquin R at Jersey Point | 427.64 | 452.87 | 455.02 | +27.37 |
| reserved_oct18 | Old R at Bacon Island | 79.12 | 87.21 | 88.20 | +9.07 |
| reserved_oct18 | Middle R at Middle River | 48.27 | 51.84 | 51.98 | +3.71 |
| reserved_oct18 | San Joaquin R at Prisoners Point | 40.98 | 44.31 | 44.64 | +3.66 |
| reserved_oct18 | Sacramento R at Port Chicago | 2912.59 | 2910.16 | 2910.66 | -1.93 |
| reserved_oct18 | Sacramento R at Collinsville | 459.09 | 448.83 | 448.69 | -10.41 |
| reserved_oct18 | Sacramento R at Emmaton | 598.41 | 588.29 | 586.99 | -11.42 |
| reserved_oct18 | San Joaquin R at Antioch | 410.30 | 456.51 | 459.83 | +49.53 |
| reserved_oct18 | San Joaquin R at Jersey Point | 120.73 | 135.72 | 138.06 | +17.32 |
| nov02 | Old R at Bacon Island | 114.57 | 121.27 | 121.53 | +6.97 |
| nov02 | Middle R at Middle River | 73.59 | 77.75 | 77.74 | +4.15 |
| nov02 | San Joaquin R at Prisoners Point | 64.96 | 67.54 | 67.29 | +2.33 |
| nov02 | Sacramento R at Port Chicago | 2177.96 | 2175.38 | 2175.30 | -2.66 |
| nov02 | Sacramento R at Collinsville | 632.96 | 651.63 | 651.30 | +18.33 |
| nov02 | Sacramento R at Emmaton | 803.37 | 785.13 | 785.13 | -18.24 |
| nov02 | San Joaquin R at Antioch | 742.85 | 791.28 | 792.07 | +49.22 |
| nov02 | San Joaquin R at Jersey Point | 195.65 | 209.95 | 210.85 | +15.20 |
| storm_nov17 | Old R at Bacon Island | 90.21 | 95.39 | 98.18 | +7.97 |
| storm_nov17 | Middle R at Middle River | 80.76 | 82.64 | 83.46 | +2.70 |
| storm_nov17 | San Joaquin R at Prisoners Point | 47.69 | 49.04 | 50.25 | +2.56 |
| storm_nov17 | Sacramento R at Port Chicago | 2705.18 | 2701.38 | 2684.61 | -20.57 |
| storm_nov17 | Sacramento R at Collinsville | 631.96 | 622.78 | 605.14 | -26.82 |
| storm_nov17 | Sacramento R at Emmaton | 149.73 | 151.54 | 165.89 | +16.16 |
| storm_nov17 | San Joaquin R at Antioch | 271.34 | 259.68 | 237.10 | -34.24 |
| storm_nov17 | San Joaquin R at Jersey Point | 197.53 | 191.01 | 199.74 | +2.20 |

## Causal baseline panel

This is a **separate common mask** including the three controls. Its observation
counts are 10,596; 10,512; 10,203; and 10,492, respectively. Missing pre-origin
periodic slots remove support from every candidate in this panel; do not compare
these scores directly to the preceding panel. No past gap is interpolated for
the controls. All still have 112/112/112/110 accepted station-days.

| Window | Raw QUAL | Our / HYDRO | Own water | Last reading | Prior 25h mean | Repeat prior 24h |
|---|---:|---:|---:|---:|---:|---:|
| oct03 | 813.988 | 825.733 | 826.262 | 375.755 | 430.001 | 430.034 |
| reserved_oct18 | 583.101 | 589.825 | 590.594 | 489.959 | 452.897 | 456.089 |
| nov02 | 608.410 | 618.394 | 618.565 | 880.578 | 536.966 | 527.239 |
| storm_nov17 | 529.453 | 526.706 | 522.931 | 586.716 | 552.466 | 547.025 |

The prior 25-hour mean and prior-day repetition beat our own-water aggregate
absolute daily error in the first three windows, but lose in the storm.
Persistence wins the first two and loses the last two. These controls have
pre-origin target observations; the free models do not assimilate those targets,
but do receive known future forcing. This is event-time causality, not verified
as-issued availability. A good tidal-day mean baseline does not model a spill,
re-entry or the changing tidal concentration curve. Every baseline's station,
day and regime harms and raw quarter-hour errors are in `results.json`.

## What raw QUAL clarifies

At Port Chicago, raw QUAL retains the same large low mean as our transport:
roughly -2,180 to -2,908 uS/cm. This error was not introduced by replacing QUAL
with our transport in these cases. Source processing, boundary representation,
common geometry and initialization remain relevant; this is not a unique causal
partition.

At Emmaton, raw QUAL is also too strongly oscillatory and early, while our
published output has a larger discrepancy. Raw QUAL's M2-like amplitude ratio is
1.82–2.28 versus 2.27–2.86 on our own-water path; raw QUAL is 1.50–2.17 hours early
versus 1.58–2.31 hours early on our path. Raw QUAL's centered RMSE is lower in
all four cases: 762/919/1,021/629 versus 887/1,087/1,218/723 uS/cm. Thus there is
both a shared problem and an additional output-path discrepancy. The later
endpoint audit shows that transport and sampling effects must be separated
before attributing this additional error to numerical transport.
The 14-day harmonic fit is descriptive, not an independently measured travel
time or a resolved constituent analysis. No series was shifted to improve skill.

## Primary data and processing identity

The acquisition manifest preserves 16 successful requests: two station metadata
pages and two chunks for each of seven specified series. Raw values, units,
flags, `date`, `obsDate`, URLs and hashes remain in the evidence archive. All
retrieved flags are blank, which is **not** QA approval. CDEC labels are
interpreted as year-round PST, consistently with the existing adapters; no
score-selected clock adjustment was used. Current station pages do not alone
verify every logger's timestamp or temperature-compensation setting.

On every common timestamp in all four cases, MRZ100H equals MRZ100E sampled at
the hour, and EMM100H/102H equal their event counterparts at the hour. They are
not the preceding-hour four-sample mean. Frozen EMM scoring observations match
fresh primary EMM100E exactly at 1,344/1,343/1,344/1,344 common times. The scored
observations have not been replaced or revised.

| Window | MRZ changed hourly inputs | Frozen minus primary mean | Hourly RMSE | Maximum difference | Existing hourly pipeline reconstructed |
|---|---:|---:|---:|---:|---:|
| oct03 | 66 | -97.055 | 1025.940 | 7079.250 | 336/336 |
| reserved_oct18 | 55 | -154.755 | 861.725 | 5721.250 | 335/335 |
| nov02 | 38 | -46.946 | 738.099 | 4756.000 | 302/336 |
| storm_nov17 | 40 | +35.722 | 694.287 | 5271.330 | 312/335 |

The exploratory reconstruction uses the actual existing CDEC 1–60,000 uS/cm
range and 500 uS/cm isolated-neighbor screen, followed by the existing linear
bridge of at most six hours and carry-forward for remaining gaps. It reproduces
all 671 compared October hourly stamps (336 + 335) within 0.00334 uS/cm. Those two cases' 66 and 55 changed
hours are exactly the hourly rejects. Their flags are blank; 48 and 42 of those
rejects survive the same threshold applied to 15-minute readings. The quality
rule depends materially on sampling interval and can remove a different set of
tidal extrema even when the underlying hourly readings are identical.

For November, 34 and 23 hourly residuals remain. The original global gauge-store
history and revision history are not frozen here, so incremental ingestion,
window-edge retention and provider revisions are possible explanations, not
findings. All residual timestamps and values are retained in
`processing-audit.json`. We have not proved that every rejected peak is valid
physics, and no filter was disabled or model replay claimed as an improvement.

MRZ102E is listed as active but supplies **zero valid nonnegative values** in
these four cases and across the retrieved interval (9,616 unusable records).
An active metadata listing is not evidence of available bottom observations.
EMM102E is available: its mean is below EMM100E by about 84/160/170/22 uS/cm,
with RMS differences of 307/403/362/179. Sensor labels alone do not establish a
representative vertical average, sensor health or a correct averaging weight.

The historical CEMP protocol describes nominal one-metre sampling and bottom
sensors two metres above the bed at Martinez, Mallard Island and Antioch. That
is historical protocol evidence, not confirmation of the 2026 setup; it does
not cover USBR-operated Emmaton. See the official [CEMP QAPP, PDF p.194](https://water.waterboards.ca.gov/waterrights/water_issues/programs/drought/tucp/docs/2022/20221101_cond9_usbr.pdf).
Current [MRZ metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MRZ)
and [EMM metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=EMM)
are frozen in the archive. MRZ explicitly describes its data as preliminary and
subject to revision. Ingestion consistency does not establish depth-averaged
boundary representativeness.

## Emmaton physical placement

The configured bundle was recovered from the actual path
`dsm2/inputs/grid-2026-04-16/shapefiles`; its archive hash is in the receipt.
DWR `emm` and `emm2` are collocated. Current CDEC coordinates are approximately
4.6 m from those points, provisionally treating CDEC latitude/longitude as
WGS84 because its horizontal datum is unstated. Both solvers' EMM/RSAC092 output
uses the end of channel 495: 4,177 feet, or 1,273.150 m. The oriented drawn
centreline is 1,273.225 m long. The current point is approximately 133.6 m from
its nearest endpoint; the old DWR station point was already 129.0 m from it.
The schematic downstream node is also about 399.6 m from that drawn endpoint.

This does not support a gross wrong-station identity or a newly introduced
kilometre-scale placement error. It also does not prove a bank point is an
adequate cross-section/depth-average observation operator. No output location
was moved to fit salinity. Depth, cross-channel variation, horizontal-datum
precision and legacy geometric representation remain limitations.

## Physical and predictive verdicts; next experiment

The matched control, raw-data provenance and processing diagnosis are sound.
They add understanding, not a new validated physics improvement. Our model is
not yet demonstrably better than raw QUAL or strong simple baselines across
these stations. Existing exact land-exchange improvements remain valuable for
conservation but do not explain these much larger errors.

1. Declare a separate MRZ quality-control experiment before replay: preserve
   primary flags and hard missing/range checks, make spike evidence explicit and
   duration-aware, retain the old processed boundary as control, and account for
   altered incoming EC-volume. Examine all stations and both mean/tidal errors.
   Resolve or explicitly bracket November's 57 remaining processing residuals.
2. Audit our archived-water transport against raw QUAL around Emmaton using
   fixed inputs and numerical refinement/analytic transport controls. The
   additional amplitude error warrants investigation before adding storage,
   layers or score-fitted dispersion. A common early phase remains even in QUAL.
3. Use targeted spatial initialization and genuinely untouched or prospective
   events against the same causal baselines. The current four cases cannot be
   reused and described as new holdouts. Do not promote uniform boundary +10%,
   blind top/bottom averaging or a fitted clock shift.

No new intervention replay, deployment, public messaging or production setting
change was performed in this tranche.

## Reproduction and evidence

`README.md` documents commands. `receipt.json` links the immutable source archive,
full input/code hashes, prior trace signature and every extraction receipt.
`compatibility.json`, `results.json`, `primary-results.json`,
`processing-audit.json` and `geometry-audit.json` retain complete checks and
all harms. `matched-evidence.tar.gz` contains exact matched arrays/masks,
primary raw responses, DWR geometry and an independent arithmetic checker;
`evidence-manifest.json` gives its hash. Full original DSS/HYDRO closure remains
on compute with its hashes, not duplicated in the small archive.

The independent coordinator audit rebuilt 288 station/branch/panel rows,
4,014 accepted daily branch rows and 13,564 numeric checks without importing
research metric functions; discrepancies were zero. Six focused tests passed
with the actual native module on compute; nine local tests including the primary
postprocessor passed, and Ruff F/E9 passed. The matched service used 6.371 CPU
seconds and a reported 94.3M peak; primary diagnostics used 0.479 CPU seconds
and 64.4M. Both were bounded by one CPU/8 GiB. Worker and GEFS timer were active
afterward. The subsequent filter reconstruction used pure Python only, and the
geometry audit used the archived shapefiles locally.
