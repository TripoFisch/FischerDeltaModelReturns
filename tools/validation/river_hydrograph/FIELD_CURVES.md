# Full concentration curves expose a travel-time validation gap

The native engine conserves and recovers all simulated tracer mass in this
experiment. It can nevertheless send a spill through a reach much too
quickly when a sparse bridge velocity is used as the reach-average speed.
Numerical convergence does not resolve that hydraulic error.

`field_curve_plan.json` was frozen before scoring on 4 December 2026 at
16:44:37 UTC. `field_curves.py` runs the actual `fdmr_py.reach_arrivals`
parcel steps on nine previously studied Maryland releases, with Deng
lateral mixing and zero added storage. It samples the first measured
concentration curve, then predicts each of the three downstream curves.
No coefficient is fitted. The complete experiment has 81 site/run rows.
The earlier Maryland benchmark and all of its results remain unchanged.

![Full tracer curves at the three prespecified convergence cases](field-curves.png)

## What the stricter test changes

The earlier shape test deliberately used measured dye-centroid speeds and
normalized each predicted cloud within the measured sampling window. That
tests conditional spreading, not predictive travel time. It can hide
particles arriving before or after the field samples.

The new comparison retains the original parcel count through every segment,
including any unarrived particles. It reports mass before, during and after
sampling; horizon-censored mass; full-mass p5/p50/p95/p99; peak mass flux;
centroid/spread; and distance between complete cumulative arrival curves.
Predicted mass is never rescaled into the observed window. Observed shapes
are conditional on the sampled concentration support; raw field recovery
and conservative mass ratios are retained separately.

One variant uses the release's arithmetic mean of independently measured
bridge/current-meter velocities. Width and depth are also measured means;
slope is the mean available endpoint value for each segment. This is a
**sparse section proxy, not surveyed reach hydraulics**. The declaration
uses all available measurements for the release, which can include
sections outside the four selected sampling sites and, where the source
labels them, prior measurements. The second variant uses the dye's own
centroid speed to isolate shape error and is explicitly not a travel test.

## All nine final-site comparisons

CDF distance is the time integral of the absolute difference between
cumulative arrival distributions, in hours; lower is better. It compares
all predicted arrivals with the sampled observed shape. Observed field
tails beyond the last sample are unknown.

| Stream / case | Observed centroid h | Bridge-proxy centroid h | Bridge-proxy CDF distance h | Dye-timed shape CDF distance h |
|---|---:|---:|---:|---:|
| Antietam 1 | 69.30 | 27.76 | 41.54 | 3.11 |
| Antietam 2 | 24.01 | 14.48 | 9.54 | 0.33 |
| Antietam 3 | 41.50 | 20.48 | 21.02 | 1.08 |
| Monocacy 6 | 51.51 | 56.59 | 5.12 | 1.29 |
| Monocacy 8 | 29.01 | 22.69 | 6.32 | 0.71 |
| Monocacy 9 | 110.69 | 56.47 | 54.23 | 7.69 |
| Conococheague 10 | 16.69 | 16.76 | 0.47 | 0.55 |
| Conococheague 11 | 39.98 | 29.13 | 10.85 | 1.38 |
| Conococheague 12 | 8.05 | 8.12 | 0.15 | 0.16 |

At the last Antietam site, all bridge-proxy particles arrive before the
observed sampling window in each of the three cases. In low-flow Monocacy
case 9, 99.075% arrive before that window. Renormalizing inside the window
would conceal the seriousness of these discrepancies. Conversely,
Conococheague cases 10 and 12 demonstrate substantially better travel
agreement. This is not a uniform failure or a universal correction factor.

All 81 runs have 100% eventual simulated recovery and zero mass-partition
residual. At the three predeclared convergence cases (1, 9, 12), halving
the 300-second timestep, quadrupling 4,000 parcels, or changing the seed
moves final-site centroid by at most 0.044 hours. The largest p99 change is
1.40 hours in case 9: the far tail has greater sampling uncertainty than
the centroid. Both are small against that case's 54.23-hour travel error.
Convergence is evidence about numerical stability, not field accuracy.

The current no-storage shape comparator is still too narrow or has the
wrong peak/tail balance in several cases despite receiving the observed
travel speed. Thus reach volume/travel and mixing/storage are distinct
problems. Neither is solved by selecting a good centroid score alone.

## What field evidence supports next

The full curves and independent section measurements come from
[Nordin and Sabol, USGS WRI 74-20](https://doi.org/10.3133/wri7420).
Their existing repository transcription retains source recovery ratios;
the final-site raw mass relative to the first site ranges from 0.365 to
0.899 in these nine cases, whereas conservatively corrected mass ratios
are approximately one. Raw dye loss, sampling and mixing uncertainty must
not be interpreted as failure of conservative numerical mass accounting.

[Lee's USGS Willamette Basin study](https://pubs.usgs.gov/wri/1995/4078/report.pdf)
provides a second, separately identified field dataset. The visually
checked Table 1 targets are retained in `historical_targets.json`. In the
10 June 1992 Willamette release, the reported leading-to-trailing duration
increases from 1.37 hours at river mile 156.5 to 4.95 hours at mile 141.2;
peak concentration drops from 6.82 to 1.33 µg/L. Those are direct source
statistics, not p95 mass intervals. Figure 2's full curves are on the
Clackamas, not the Willamette mainstem. The summary table does not supply
all numerical concentration samples or independent reach areas, so no
Willamette-calibrated Sacramento coefficient is claimed.

Priority measurements are reach-scale active area/volume, pools and side
storage, water-level changes, and dye curves sampled far enough into the
recession to measure recoverable mass. Repeated flows and independent
events can separate velocity, lateral mixing and transient storage. Bend
geometry/sinuosity can then inform a physical mixing mechanism, tested
against peak, spread and tail together; it cannot repair an arbitrary
reach-volume error by itself.

The native reach helper reinitializes lateral positions at each segment
boundary. This is a disclosed interface approximation, not the persistent
lateral-state whole-river tracer. The previous Sacramento publication
benchmark in `README.md` remains the end-to-end native river test; these
Maryland field cases are not Sacramento validation and are not new
holdouts, because earlier model development already used them.

## Correct interpretation of Mossdale issue #169

The [June 2005 Fischer Delta Model report](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/wq_control_plans/2006wqcp/exhibits/append2/sjrg/sjrg-24.pdf)
contains simulated releases in **water years 2000 and 2001**. These are not
observed 2005 dye releases. `historical_targets.json` now records all seven
24-hour release dates and the visually checked Table 2 export/diversion
and Martinez passage fractions, with the original PDF hash. Internal
channel passage columns cannot be added as exclusive mass destinations.

A matched #169 replay still needs the historical tides, river inflows,
exports/diversions and barrier/gate operations, including separate
historical and seven-day-shifted tide scenarios. That historical-input
reconstruction and current-engine replay are not completed here. This is
a model-to-model comparison, kept separate from the observed Maryland and
Willamette tracer evidence.

## Reproduction and retention

Run `python tools/validation/river_hydrograph/field_curves.py NEW_OUTPUT`
with the native module installed. `plot_field_curves.py RESULT_JSON
CURVES_NPZ FIGURE` regenerates the figure and verifies the trajectory hash.
Compact results are in `field_results.json`; `field_receipt.json` locates
all raw parcel times and both reproducibility runs on the compute server.
The complete 3.4 MB array archive is retained outside Git. All 81 metric
rows and the compressed NPZ reproduced exactly after source lint cleanup.
Independent review corrected observed first/second moments to integrate
the declared piecewise-linear curve exactly; it also makes full-distribution
distances null when some model mass is censored. `rescore_field_curves.py`
recomputes derived scores from the unchanged arrival arrays and links the
original result hash. All raw native results remain retained. Ten regression
tests cover local-budget cancellation, missing support,
precise curve sampling, out-of-window/censored mass, and null arrival
timing when no parcel has arrived. No live physics was changed.
