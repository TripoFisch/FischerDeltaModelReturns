# Keswick-to-Delta operations and travel-time audit

The April 2026 release event gives a useful independent test of river timing.
The current river model reconstructs flow by blending upstream **and advanced
downstream** records. Its close agreement with those same gauges is not
independent forecast skill. This experiment withholds future mainstem targets
from the independent predictions, using actual upstream releases and tributary
flows. It is a **perfect-operations hindcast**, not an as-issued forecast.

## Reproduce

Use an isolated directory and an immutable store backup containing historical
channel measurements. Never point the fetcher or benchmark at the live store.

```sh
python tools/validation/river_operations/fetch_observations.py \
  --out DATA --channel-backup BACKUP.sqlite --supplemental \
  --region regions/sf-bay-delta
python tools/validation/river_operations/run.py regions/sf-bay-delta DATA OUT \
  --element-m 1000
```

The fetcher preserves source bytes, URLs, receipt times, hashes and quality
flags. Add `--offline` to replay cached responses without network access.
The offline replay reproduced all **41,866** mainstem and supplemental records.
`run.py` refuses a changed river line, reads databases without writes, and emits
full scores, trajectories, fitted sections, source/code hashes and input gaps.
Repeat with `--element-m 500` for the spatial sensitivity check.
The published result uses dataset-relative and code-relative file identifiers;
absolute machine-local path keys were removed. Its publication provenance
retains the original artifact hash. Every numerical result and source/code
digest is unchanged.

Data span April 1–25 in America/Los_Angeles. The origin is April 8 at 07:00 UTC.
All fitted channel measurements precede April 1. Each input and target supplies
its own 72-hour pre-origin baseline. Static line geography was built in November;
it is explicitly post-event geography, not an archived April model configuration.
The existing 1.5-times-water-speed law uses pre-origin mean flow and pre-event
sections. No coefficient was fitted to these event outcomes.

## Measured result

The release pulse window is April 8–17; April 20–25 is a separate later storm.
These are RMSEs in m³/s on identical quarter-hour target samples within each row.
The mainstem targets after the origin enter only scoring and the labelled
reconstruction. Estimated Verona readings are excluded even when USGS marks
the overall record approved.

| Gauge | Pulse pairs | Persistence | Release, no lag | Release, existing lag | Release + tributaries | Later storm: release + tributaries |
|---|---:|---:|---:|---:|---:|---:|
| Bend | 960 | 112.21 | 36.29 | 21.15 | 20.55 | 14.67 |
| Colusa | 960 | 108.62 | 89.37 | 40.48 | 33.08 | 59.50 |
| Wilkins | 959 | 119.57 | 102.16 | 42.31 | 29.81 | 61.71 |
| Verona | 871 | 319.00 | 291.74 | 219.37 | 85.28 | 97.16 |
| Freeport | 960 | 459.95 | 426.98 | 356.57 | 69.29 | 104.70 |

The later storm's matched counts differ from the pulse and are recorded in
[the full result](results/20260408-operations.json). At Verona and Freeport the
tributary route has later-storm NSE **−0.288 and −0.061**: it beats persistence
but is worse than that window's observed mean. The improvement is useful, not
evidence that downstream physics is solved. Freeport's separate native USGS
tidally filtered target gives RMSE **47.43** in the pulse and **89.97** in the
later storm. The instantaneous reconstruction is excluded from that filtered
comparison because it has not received the same filter.

The existing Keswick–Bend wave lag is **14.09 hours**. The independent historical
[CDFW/PSMFC travel-time table](https://data.sacriver.org/assets/06942155460a79991fdf1b57f641b1b4/application/pdf/FINAL_Dewatered_Redds_and_Juvenile_Stranding_report_2016-17_as_of_10-04-17.pdf#page=49)
gives **7 h 50 min from the Keswick gauge** to approximately Bend (RM260.5;
the gauge is RM260.4). Its pulse RMSE is **18.11**, crest **0.75 hours late**,
versus **7 hours late** for the existing lag. But its half-excess recession
crossing is **23.16 hours early**. A better crest delay does not reproduce the
whole hydrograph. This historical table is independent evidence, not a universal
coefficient or a solute travel-time calibration.

The [Reclamation announcement](https://www.usbr.gov/newsroom/news-release/5313)
describes the April release; actual measured Keswick flow peaked at **11,600 cfs**,
not the roughly 10,000 cfs announced. Colusa and Wilkins' largest peaks in the
whole data window belong to the later storm, so their whole-window offsets
must not be called this release's travel time.

## What the checks establish

Halving element length retained every matched count, changed wave delay by
less than **0.71 seconds**, and changed independent-route RMSE by less than
**0.00045 m³/s**. See [resolution evidence](results/20260408-resolution.json).
This checks numerical sensitivity of the lag calculation, not convergence of
a dynamic hydraulic solver.

Doubling **8,639 post-origin downstream observations** changed all five scored
observed trajectories and all five reconstruction trajectories, while leaving
all **21 independent prediction trajectories** and five time arrays unchanged.
See [causality evidence](results/20260408-causality.json). Reconstruction remains
inside the same native and daily scoring cohorts, explicitly labelled as not
independent. Its pulse RMSE of 0.06–1.95 m³/s measures reconstruction fidelity.

Timing uses the midpoint of a contiguous equal-maximum plateau. Flat series,
gaps, missing window edges, separated equal crests and boundary maxima have
undefined event times. Recession is the first post-crest crossing of half the
series' own peak excess above the baseline. Missing or censored timing stays
null. Native excess volumes integrate only covered intervals; daily means do
not generate a second, misleading volume estimate. These are positive flow
anomalies, not a closed water budget or contaminant mass.

## Physical and input gaps

- The lower Feather FSB gauge already includes Yuba. Adding Yuba again would
  double-count it. Bear joins below FSB and is included separately. Oroville's
  configured USGS site has no continuous discharge for this event.
- FSB is 34.220 km above the Sacramento; Bear joins 19.934 km above its mouth.
  These records are provisionally placed at the confluence without their own
  gauge-to-mouth transit. This is a timing uncertainty, not a measured zero lag.
- Event-resolution diversions, returns, Colusa Basin Drain, smaller tributaries,
  and storage exchange remain incomplete. The baseline is an initial offset,
  not an inferred future lateral inflow. Mill Creek was fetched but its join
  is not configured in this diagnostic.
- Translation models no attenuation, backwater, floodplain storage or solute
  dispersion. A nearly flat tidal area–flow relation at Freeport cannot yield
  credible kinematic celerity by differentiation. [USACE applicability guidance](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/channel-flow/applicability-and-limitations-of-channel-routing-models)
  also rules out treating a steep-channel kinematic approximation as a general
  solution to this low-gradient, backwater-influenced river.

Next: route tributaries from their actual gauges, close the operational water
inputs, test multiple release and storm events, and constrain channel/storage
geometry before choosing a dynamic downstream extension. Validate a spill's
arrival distribution and tail separately with tracer observations. A fitted
"windiness" multiplier cannot substitute for that evidence. Production river
physics is unchanged by this diagnostic.
