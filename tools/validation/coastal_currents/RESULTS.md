# Coastal currents: better edge fluxes, modest radar gains, unresolved offshore accuracy

**E1 is withheld from production.** It removes the demonstrated opposing normal flow at the repaired Bay–coast join and passes the original numerical and supported late-block radar screens. However, a subsequent water-transport diagnostic finds greater divergence near the join without any compensating water-level/storage change. This new diagnostic was requested after the primary outcomes; it is not a retroactively declared gate. It changes the scientific decision despite the original screens passing.

Across the full coastal radar sample, E1's surface-current vector RMSE is **0.24594 m/s**, compared with **0.24638** for the existing correction. Both lose to **zero current, 0.22896 m/s**. On a separate common sample, yesterday's observed current also beats both. Seven-day physical-Gate dye fractions are unchanged in all 64 fixed phase/seed/mode comparisons. Later differences are small and mixed; repeated offshore mesh crossings fall substantially.

![Current diagnostics and observation controls](evidence/current-comparison.png)

## Fixed method and interpretation

The [plan](plan.json) was recorded at 2026-12-05 06:00:20 UTC (local December 4), before candidate observation/dye outcomes. Candidate implementation is commit `2a2d08e74c95ac95bb347bfcec069e4883417c82`, the same tested Python overlay. The [decision amendment](decision-amendment.json) specifies no aggregate held-block RMSE increase, no supported regional increase exceeding 5%, and maximum speed/triangle-gradient no more than twice the control. These are engineering screens, not oceanographic standards. Its manually typed timestamp is explicitly qualified by the actual-clock [declaration receipt](declaration-receipt.json); original bytes and the pre-execution staged source remain retained. No threshold changed after outcomes.

E1 applies the existing potential-flow/boundary-trace method to each of the **66** shared edges instead of six approximately 15 km groups. Exact reciprocal edge coordinates determine the donor flux; no nearest-edge reassignment, tangent blend, fitted coefficient, source-layer change or Bay-field change is introduced. Geometry, levels, node diffusivity, storage and all releases remain fixed. The unchanged control reconstructs the previous repaired publication with **zero** difference in every `u`, `v` and level value at all **337** hourly knots. The 64 control dye trajectories are reused only after original-spec, native-binary, geometry and encoded-field hashes pass. The copied result hashes record present bytes; the prior archived experiment separately establishes their history.

Inputs cover November 21 00 UTC–December 5 00 UTC. Observations provide **328** exact hourly labels, through December 4 15 UTC. The five fixed blocks have 72/72/72/72/40 observed hours. The late blocks were withheld from *this campaign's candidate selection*, but all these dates were previously examined. They are not new independent events. WCOFS assimilates HF radar, so agreement is a postprocessing hindcast diagnostic, not independent source-model validation or an as-issued forecast contest. The retained exact forecast cycles occur too late to supply a genuine 1–3 day forecast verification here.

Radar represents approximately the **upper 1 m** and has `time: mean` metadata. The model's upper-2 m view is an approximation, and its top-level view another. The carried velocity is Bay depth mean and coastal upper-100 m mean, full depth where shallower. These are reported separately. A favorable surface score does not validate the deeper dissolved-tracer carrier. No salt-mass, heat-flux conservation or density feedback is established by this current correction.

## Numerical benefit and cost

All comparisons use the same geometry and 337 knots. Strong normal-flow eligibility is fixed from the Bay donor alone: `|normal velocity| > 0.02 m/s`, **17,711 edge-hours**. Opposing coast normal flow falls **4,275 → 0**. The earlier diagnostic requiring *both baseline fields* above 0.02 has 15,116 edge-hours and 3,175 → 0; the earlier “21%” number belongs to that different denominator.

| Quantity | Existing section correction | E1 edge correction |
|---|---:|---:|
| Normal velocity jump RMS, m/s | 0.097238 | 0.000368 |
| Tangential velocity jump RMS, m/s | 0.126992 | 0.083071 |
| Maximum edge-discharge mismatch, m³/s | 61,914.92 | 0.003262 |
| Maximum speed, m/s | 0.939692 | 0.939792 |
| Maximum triangle velocity gradient, s⁻¹ | 0.00144471 | 0.00147776 |
| Along-seam vector roughness RMS, m/s | 0.075992 | 0.10454 |

The existing section totals were already tightly matched; the large old number is an **individual-edge** mismatch, not an error in total Bay discharge. The independent serialized-field sum and solver receipt differ slightly in last-bit arithmetic: the wrapper maximum E1 residual is 0.003855 m³/s. Both pass the unchanged flow tolerance. Maximum speed changes by 0.011%, maximum gradient by 2.29%, while seam gradient RMS rises **13.3%** and along-seam roughness RMS **37.6%**. Interior gradient RMS is effectively unchanged. Matching the production edge-flux formula does not make the nodal field a new dynamically consistent coastal hydrodynamic solution, nor eliminate all tangential mismatch.

### Subsequent transport check: why the candidate is not deployed

The independent [water-transport diagnostic](evidence/transport-divergence.json) integrates the represented piecewise-linear thickness `H` and velocity `u` as their quadratic product. Its divergence-theorem check closes to approximately 5e−9 m³/s. Over the same 337 hours, area-weighted RMS `∇·(H u)` rises **0.000614787 → 0.000675701 m/s (+9.91%)**. Across the 83 seam triangles, unweighted RMS rises **0.00272815 → 0.00401723 (+47.25%)**; interior RMS changes only +0.00245%. Maximum absolute divergence rises 0.01944 → 0.03712 m/s.

These are transport-divergence diagnostics, not a measured full continuity residual: no absolute `∂H/∂t` closure is claimed. But the candidate leaves every water level unchanged, so its **incremental** divergence has no new storage compensation. That matters physically even where radar RMSE becomes slightly smaller.

The production midpoint boundary formula gives almost zero *added* global transfer (RMS 0.0413, maximum 0.1045 m³/s). Integrating the actual linear-thickness × linear-velocity product gives an added global-transfer RMS **1,210.69 m³/s**, maximum **2,510.18 m³/s**, predominantly from land-edge covariance. For scale, the baseline signed integrated boundary-flow diagnostic has RMS 687,748 m³/s; the increment is about **0.176%** of that diagnostic. This normalization does not make the land-edge residual acceptable or establish physical tidal exchange. The land-edge increment alone has RMS approximately 1,137.5 m³/s. A product of edge means is not the exact mean of this product. The increment is the difference between branches, not their total coastal flow and not a newly observed leak. The existing field also has unresolved transport residuals. No literal accumulated water-level drift is inferred from these diagnostics.

The original screening gates did not cover this failure mode. Their reported passes remain unchanged. This is a **post-outcome scientific veto**, retained openly rather than relabeled as a preregistered failure. E1 remains an experimental diagnostic until a volume-consistent velocity/transport reconstruction addresses the problem. No further full dye runs were launched after this finding.

A final [335-hour continuity diagnostic](evidence/full-continuity.json) adds the centered two-hour difference of the retained water level to the exact mean transport divergence, on identical interior hourly labels. Area-weighted RMS `∂η/∂t + ∇·(H u)` changes **0.000617832 → 0.000678709 m/s (+9.85%)**; seam RMS changes **0.00273233 → 0.00402244 (+47.22%)**. Storage-tendency RMS alone is 5.88e−5 m/s. This confirms that the unchanged level tendency does not compensate the candidate increment.

The shared-edge cells have maximum published bed depth **68.2 m**, below the 100 m carrier cap. In deeper offshore cells, however, the carried velocity represents only the upper 100 m, so this full-domain calculation is **not a complete physical sea-surface water budget**. It is a comparison of the projected carried fields, not an observed mass imbalance, inferred vertical/lateral source, or literal accumulated level drift. The first follow-up attempt used an older diagnostic draft with an incompatible key and failed before metrics; the retained rerun uses the hash-verified final transport diagnostic and completed in 1.293 CPU seconds with 187 MiB peak.

## Observation comparison on identical support

Primary sampling requires an actual containing wet triangle, then barycentric interpolation. A point is removed if any model branch/layer is nonfinite or any containing vertex has nonpositive instantaneous depth. Thus surface, top-level and carrier panels share the same samples. A nearest-node diagnostic, limited to 2 km, uses only these already-contained points. No cross-land nearest-only expansion is allowed.

Correlation magnitude alone is insufficient: a rotated vector can correlate perfectly. Results report magnitude **and angle**, vector error, component bias and speed/direction errors. Pooled global demeaning and per-cell temporal-anomaly correlation are explicitly separate. Their correlation values must not be interchanged with older publication metrics.

| Common comparison | Pairs | Raw WCOFS 2 m | Existing 2 m | E1 2 m | Zero current |
|---|---:|---:|---:|---:|---:|
| Full coastal sample | 258,016 | 0.246919 | 0.246376 | 0.245937 | **0.228959** |
| Pacifica/Half Moon | 45,645 | 0.201809 | 0.196201 | **0.194896** | 0.199077 |
| North coast | 90,601 | 0.217055 | 0.217167 | 0.217352 | **0.208478** |
| Outer shelf | 99,999 | 0.278435 | 0.278901 | 0.278897 | **0.241162** |
| Both source meshes contain the same point | 28,284 | 0.198250 | 0.197553 | **0.192178** | 0.193070 |

Values are vector RMSE in m/s. Regions are fixed boxes and need not partition the whole domain. **The coastal near-Gate box has zero supported pairs**, because this coastal mesh begins farther offshore; the experiment does not directly validate currents at the physical Gate. Bay-owned waters have a separate 56,787-pair panel: raw SFBOFS 0.260947, Bay corrected 0.261238, zero 0.272537. The candidate leaves those Bay fields unchanged.

On the **same 28,284 overlap pairs**, raw/coarsened SFBOFS RMSE is 0.237427 versus raw/remapped WCOFS 0.198250 and E1 0.192178. This is a limited geographic, reused, assimilation-dependent comparison after existing source remapping; it is not a claim that WCOFS is universally better than SFBOFS or that native source-grid point predictions were tested.

On the separately restricted **182,723 coastal pairs** where the exact prior-day observation exists, RMSE is raw 0.233286, existing 0.232303, E1 0.231681, zero 0.216600 and **24-hour observed repeat 0.209277**. The repeat is a strong explanatory baseline here, not a validated forecast service. Over the overlap subset it instead loses to E1; spatial scope matters.

Across the five blocks, E1's full coastal RMSE changes approximately −0.007%, −0.423%, −0.126%, −0.066% and −0.256%. The last two pass the declared aggregate gate. Pacifica's late changes are −0.657% and −1.435%; north-coast final-block error rises **0.333%**. All supported regional gates pass, while the near-Gate no-support gates remain unverified. These small changes do not establish statistical significance or broad predictive improvement.

The [time-operator amendment](time-operator-amendment.json), made before observation outcomes, retains instantaneous, centered-hour and preceding-hour means on one stricter common interior mask. E1 RMSE is 0.233571, 0.232522 and 0.234882 respectively; the control is 0.234100, 0.233063 and 0.235381. No best time shift was selected. The correct radar averaging label convention remains unresolved.

An independent reread of the fixed NOAA box retained DOP and sampling metadata. Its u/v values and missingness match the original cache exactly. All original finite vectors pass both declared HDOP <1.25 and <10 geometry screens, so neither changes any result. This is not full QARTOD certification or independent truth: no instrument-specific flag record was retained by the original adapter. Original status metadata says 317 cached hours whereas the actual NPZ contains 338; the audit uses and hashes the actual arrays rather than inferring them from that stale count.

## Same dye releases: limited downstream effect

The four proxy sites, four November 21 UTC phases and seeds 2027/2028/2029 repeat the earlier study: 48 diffusive and 16 zero-diffusion cases per branch, 4,096 conservative unit-mass parcels each. The archived user click coordinates are unavailable. Native binary `29e32c850454c88887987848764e07db661741832764d8fd718675c397a1524c` is unchanged. There are **192 total cases**, including 128 new E1/raw runs and 64 identical reused controls. All **62,784 hourly ledgers** close with zero lost or unsupported transfer and no outer-domain exit.

“Currently outside Gate” uses the existing model's physical-Gate triangle classification sampled every 300 seconds. It differs from ever-exited/ever-returned tags and the farther-offshore Bay–coast mesh join. It is not a permanent-export probability. No test forces dye to flush faster.

| Diffusive proxy release | Day-seven outside, all three branches | Calendar-end control | Calendar-end E1 | E1 minus control |
|---|---:|---:|---:|---:|
| Chipps | 0% | 0.0305% | 0.0305% | 0 points |
| Sacramento cut | 0% | 0.0061% | 0.0061% | 0 points |
| Deep Richmond | 26.329% | 47.424% | 47.233% | −0.191 points |
| Gate-inside | 46.708% | 65.413% | 65.544% | +0.130 points |

All **64 matched cases** have unchanged day-seven supported outside, ever-exited and ever-returned fractions. The same is true of the raw coastal diagnostic, which deliberately breaks seam-flux consistency. The common calendar endpoint is December 5 00 UTC; release ages differ 336/330/324/318 hours. Richmond's paired tail outside change spans −1.221 to +1.245 percentage points, Gate-inside −0.854 to +1.147. Zero-diffusion paired fractions are unchanged. Three random seeds and four phases describe numerical variation, not calibrated uncertainty.

Gross offshore entries/returns fall in every diffusive Richmond/Gate pair: mean Richmond entries **3,601.8 → 2,290.9**, returns **3,352 → 2,023.5** unit mass; Gate-inside entries **8,280.1 → 5,306.6**, returns **7,874.4 → 4,867.1**. These repeated-transfer totals can exceed released mass and are **not unique particles or export fractions**. Raw coast produces many more repeated transfers, reinforcing the need for interface consistency, but fewer handoffs alone is not observed skill.

At the calendar endpoint, Richmond ever-returned is 76.876% → 76.900%; Gate-inside 99.329% is unchanged in the mean. Richmond current Suisun/Carquinez fraction changes 0.4049% → 0.4171%; its ever-reaching fraction 9.8511% → 9.8267%. These tiny mixed effects do not resolve the larger Bay retention/upstream-transport validation question. Chipps and Delta never reach the coastal mesh in these runs, so changing only coast cannot materially improve those trajectories.

![Matched dissolved-dye curves](evidence/dye-curves.png)

## Decision and next work

Do **not** promote or deploy E1 yet. Preserve its numerical edge improvement, all observation/dye results and the subsequent transport failure as evidence for a volume-consistent reconstruction. That follow-up must test the interior transport field, exact boundary product and unchanged/updated storage together; matching section or edge totals alone is insufficient.

The broader priority remains actual coastal-current error: independent current-meter/drifter or suitably withheld radar checks, properly matched vertical/time operators, and as-issued source-cycle comparisons. Better layer-specific transport and density-driven exchange require separate evidence and physics work. E1 neither adds that feedback nor validates floating, settling or sediment-bound pollutants. The previously deployed nearshore geometry repair is a separate change; withholding this current candidate does not undo that demonstrated receiver repair.

Production uses normal field packing and horizon-dependent diffusivity, whereas this controlled experiment holds F32 field encoding and existing coefficients. Tiny encoding effects affected prior deterministic trajectories, so these percentages are not a promise that the live viewer will trace identical paths. No 14-day accuracy claim follows from 14-day historical source support.

## Reproduction and retained failures

Canonical root: `/srv/fdmr-compute/research/coastal-currents-20261204h`. Field reconstruction is `results/fields-h2`; radar scores and dense pairs are `results/radar-h2`; raw new dye curves `results/replays-h3`, controls `results/reused-controls-h3`, final scores `results/replay-scores-h4`.

Run `inventory.py`, `build.py`, `score_radar.py`, `prepare_replays.py`, the unchanged `nearshore_join/launch.py`, then `score_replays.py`. The immutable source snapshots, source-file hashes, field parity, observed-pair arrays, every fixed-case panel and independent audit receipts are retained. Public sparse evidence preserves exact dtypes and **every value on every score mask**, including neighbors needed by the declared timing sensitivities; dense unsupported values remain archived on compute.

The first inventory failed on a print-statement syntax error, then passed unchanged scientifically. The first field build wrote valid arrays but failed while requesting a nonexistent receipt key `before`; the rerun uses the actual matcher key `noaa`. The first dye summary omitted calendar-end aggregates because `336.0` and `336` were different string keys; h4 fixes only that lookup, retaining all original trajectories and 72/168-hour values. No failed numerical/observation gate was loosened. Native runs used 5,223.997 CPU seconds with approximately 2.0 GiB peak under the 24-CPU research cap; the normal worker and GEFS remained active.

The guarded **E1 research wrapper** reproduces the frozen candidate's `u`, `v`, level and depth views exactly over all 337 knots, with 98 native tests passing in that candidate integration test. That receipt does not establish a production default or deployment: E1 is withheld. Only independently accepted support/failure handling may be integrated while the existing section method remains active.

## Safe production change

The final release retains the existing six-section correction. Its currents, levels and both current views exactly reproduce the frozen control at all 337 hours, and 112 native regression tests pass. The release requires actual finite donor fields and exact reciprocal geometry before publication; failed required joins can no longer silently publish unjoined currents. Optional diagnostics remain separate, and the source-overlap diagnostic is evaluated before correction. Neither E1 nor E2 is the production default. The tested source and parity receipts are attached to the notebook.
