# Particle timestep sensitivity: shoreline and storage repairs

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/particle-timestep-repair-20261205.html) · Coupling and restart · 2026-12-05 · completed

Shoreline drift and storage endpoint probabilities are repaired and analytically verified. All 176 Bay/component replays conserve dye, but numerical sensitivity improves only locally: Chipps Delta occupancy 0.222 to 0.157 percentage points for dispersed clouds; Richmond outside-Gate occupancy 0.180 to 0.185. Three of 80 averaged checks still fail in each version. Exact-state restarts demonstrate local path stretching and nonmonotonic refinement; observed river gains remain small and mixed.

## Question

Which confirmed shoreline and storage defects cause timestep dependence, and what actually improves in the Bay dye replays and existing river observations when those defects are repaired?

## Method

Freeze the primary experiment before new outcomes: 168 baseline/repaired cases using the same 21 Novemberâ€“5 December 2026 development forcing. Hold model exchange and Gate sampling at 300 seconds, use 4,096 unit-mass parcels, and compare internal steps of 60, 30 and 15 seconds. Production remains at 60 seconds. No current field, geometry, coefficient or release is tuned to make dye leave faster.

Separate 12 advection-only isolation cases per branch from 48 dispersed releases at four sites, four phases and three seeds, plus 24 dispersed refinement cases. Disable only mesh storage in the storage-off controls. Retain eight predeclared shoreline-only/storage-only attribution cases.

Diagnose shoreline displacement with independent reflecting-box solutions, rotated and translated geometry, long multiple-reflection paths and a four-hour shore-directed current. Continue from the exact wall contact and retain the full reflected residual instead of adding a centroid-directed offset or stopping after nine reflections.

Use the exact finite-step capture probability for a fixed well-mixed near-mouth water volume. Preserve linear drained-volume fractions for shrinking marsh stores. Use the exact two-state endpoint distribution for river dead zones, including unobserved leave-and-return transitions within a step.

Rerun the unchanged Rhine and Maryland dye scripts with independently compiled old and repaired Python bindings. Report Maryland scores at the old fitted storage ratios separately from repeating its existing leave-one-release-out fit.

A first river build reused a stale native artifact and was rejected. Preserve that failed attempt. Require separate Cargo targets for each source and timestep, compiled runtime identity, distinct native modules and a native behavior check. Six additional build-integrity baseline repeats must reproduce all 2,016 hourly rows before interpreting the repaired Bay runs. These repeats are integrity checks, not independent scientific cases.

After the unchanged Richmond isolation result, declare a separate 24-case restart experiment at hours 48, 72 and 120. Run each for six hours at 60/30/15/7.5 seconds and perturb the finest-step initial position by plus/minus one centimetre in x or y. Require exact native initial states and exact reproduction of the original 15-second continuation. The accepted runs follow a documented bit-exact coordinate amendment; earlier failed attempts remain available.

## Measured

Hourly finite, nonnegative mass and transfer ledgers; current outside-Gate inventory, cumulative exit and return, coastal occupancy, Delta and Suisun/Carquinez occupancy. These quantities are not interchangeable.

Two-dimensional mesh centers, quantiles and covariance, stored mass and water volume, and a fixed sample of persistent parcel tags. Tags absent from a mesh remain unmatched; they are never assigned zero displacement.

All 60/30 and 30/15 fraction differences, including failed 0.5-percentage-point mean-difference screens. For dispersed clouds compare three-seed mean curves as well as individual runs. Same random seed does not give the same physical path after timestep subdivision.

Manufactured endpoint errors, probability mass-balance solutions, river curve-shape errors and centroid timing errors. Numerical consistency is assessed separately from predictive performance against observations.

## Results

All five new shoreline regressions fail with the old walker and pass after the correction. In the four-hour manufactured shore-directed trajectory, artificial alongshore drift falls from 1.187051, 2.373803 and 4.746412 metres at 60, 30 and 15 seconds respectively to zero in recorded double precision. A 25-reflection channel path reaches its analytical 30 m endpoint instead of stopping at 23.500235 m.

For one turnover of a fixed well-mixed near-mouth volume, the old single-step capture probability was 100%, compared with the continuous solution of 63.212%. The repaired law matches that solution under one, four or twenty subdivisions. Draining-store behavior is unchanged and passes its control test.

For the declared two-state dead-zone test, the old native binding stores 63.15% of 40,000 parcels; the corrected native binding stores 19.58%, consistent with the exact 19.865% endpoint solution and the predeclared 0.8-point sampling tolerance. Both starting states and step subdivisions are tested.

All 168 primary cases and eight component cases complete: 58,272 hourly dye ledgers close with no lost/unsupported handoff or outer-model loss. Fifty fresh baseline runs exactly reproduce the earlier legacy outputs. Six separately compiled integrity repeats reproduce all 2,016 additional hourly rows, including two-dimensional/storage diagnostics.

In zero-explicit-diffusion Richmond controls, the 30/15-second outside-Gate difference remains 8.035714 percentage points and mean Bay centroid separation remains 4,219.285 m, with mesh storage on or off and with either repair alone. Stored mass is zero. Near-zero cloud covariance describes coincident parcels; it does not imply that the trajectories converge.

For the Chipps point control, the 30/15-second Delta-occupancy difference improves from 10.244896 to 10.017322 points with storage on, and from 10.605367 to 10.147240 with storage off. Mean Bay centroid separation improves from 2,106.95 to 1,936.49 m in the storage-on comparison. The component runs attribute that improvement to the shoreline repair; the storage-only result equals baseline in these controls. Large point-path sensitivity remains.

For three-seed mean dispersed clouds, 30/15-second Delta-occupancy differences improve from 0.222245 to 0.156899 points for Chipps and from 0.366332 to 0.358218 for the Delta release. Outside-Gate differences improve from 0.290135 to 0.277734 for the Gate release, but worsen slightly from 0.179933 to 0.184728 for Richmond. At 60/30 seconds the direction reverses: Gate outside-inventory sensitivity worsens from 0.347101 to 0.407918 points, while Richmond improves from 0.4195 to 0.3262. These are numerical sensitivity measures, not observed spill errors.

Across all ten metrics, four sites and both refinement pairs, each branch fails three of 80 averaged 0.5-point screens. The repaired failures are Chipps ever-in-San-Pablo at 30/15 seconds (0.562977 points), Richmond current-in-San-Pablo at 30/15 (0.538175), and Richmond ever-returned at 60/30 (0.502935). Baseline failures were Delta current-in-Suisun/Carquinez at 60/30 (0.505381), and Richmond ever-exited/ever-returned at 60/30 (0.698417/0.642855). The new failures remain explicit.

Across individual-seed and isolation comparisons, failed fraction screens increase from 52 to 62 of 320. Random paths are not coupled across step counts; these counts reinforce the mixed numerical result rather than providing an independent probability of forecast failure.

At production 60-second stepping, mean day-seven outside-Gate inventory changes by +0.583903 points for Richmond and +0.557454 for the Gate release, over the same four phases and three seeds. Individual changes range from -1.489258 to +2.294922 and -1.269531 to +2.758789 points respectively. At the final calendar endpoint their mean changes are +0.506592 and +0.166829. Chipps/Delta day-seven outside-Gate changes are zero. More dye outside is not evidence of greater accuracy.

The 24 accepted short restart cases conserve mass across 144 hourly ledgers. All 24 native initial states verify, and all 18 unperturbed 15-second continuation coordinates exactly reproduce the original cohort. Six-hour endpoint differences from the 7.5-second reference at 60/30/15 seconds are 0.108/0.220/0.012 m after the 48-hour restart, 0.800/0.830/0.049 m after 72 hours, and 3.190/1.154/0.535 m after 120 hours.

Initial one-centimetre perturbations grow by 2.66–14.89 times, 1.74–3.01 times and 4.29–16.41 times over those three six-hour windows. Refinement is nonmonotonic in the first two windows. This supports accumulated integration differences and stretching in the supplied velocity field as the next focus, without proving a unique cause, ruling out interpolation/crossing defects or treating 7.5 seconds as truth.

An independent raw-log audit verifies 176 science cases plus six integrity repeats, 60,288 ledgers and 31,786 scalar/spatial comparisons. Dye closure error is zero; the largest scalar discrepancy is 1.49e-8 in large covariance values, within the declared 1e-12 relative tolerance. Every failed fraction screen and missing spatial support is retained.

The final scorer initially rejected path spelling differences between older manifest aliases and actual runtime files. An independent check confirms all 105 forcing hashes and all 30 mesh/day aliases, which resolve through directory symlinks to the same files. The corrected guard requires a complete mesh/day bijection and verifies both paths against the original hashes. No source field, tolerance or simulation output was changed.

Against unchanged Rhine observations, Waal shape RMSE stays 0.035 per day and Lek improves slightly from 0.049 to 0.048. Absolute centroid errors worsen slightly: Waal 0.127 to 0.128 days, Lek 0.020 to 0.022 days. These mixed changes do not establish a broad predictive gain.

At the old fitted storage ratios, Maryland has four better, two worse and three unchanged shape scores, with a mean change of -0.001544 in relative-RMSE units. Repeating the established fitting procedure gives five better, two worse and two unchanged, mean -0.019311. The larger refitted change is mainly one Monocacy fold selecting a different storage ratio; it is not the effect of the transition repair alone.

## Physics

The analytical tests establish real corrections to shoreline displacement and finite-step storage endpoint probabilities. They do not establish physically correct source currents, exact time spent mobile inside a step, or fully converged long trajectories. The Richmond sensitivity remains unresolved by these repairs.

## Prediction

There is no independent Bay spill observation or new event holdout here. Existing river comparisons show small, mixed local changes. The source velocity fields are byte-identical, so radar-current accuracy cannot improve through this particle-only repair. No calibrated 14-day forecast gain is established.

## Decision

Retain the analytically verified shoreline and storage repairs, with their measured limitations and complete replay results. Keep the production timestep and source fields unchanged. Extend the local-error and perturbation-growth diagnosis, then test event-aware advection across cells, wet/depth thresholds and field-time boundaries before changing the coastal current representation.

## Limitations

These dates and proxy release sites were already exposed during development. The archived fields span the full replay; this is not a forecast using only inputs available at the release time. The exact historical browser-click positions are unavailable. Three seeds and four tidal phases describe this experiment, not calibrated environmental uncertainty.

Zero explicit diffusion still permits network routing and pool randomness. Mesh-storage-off does not remove network storage. A coincident point cloud can switch an entire fraction classification when a small displacement crosses a boundary; its fraction score must be read alongside two-dimensional positions and dispersed-cloud results.

The two-state correction fixes the endpoint state, not the exact duration mobile within a step or every hidden return's lateral reset. Marsh exposure still uses the existing near-mouth approximation and overlapping-unit priority. Network-pool exit probabilities are unchanged pending explicit transient-volume and exit-time tests.

Shore-directed source currents still produce finite-step normal reflection oscillations. The existing 10,000-traversal safety limit remains. Removing artificial tangential displacement does not repair the source field's impermeability or guarantee convergence in long, tidally reversing paths.

Maryland velocities are inferred from dye centroids, so those results validate curve shape rather than independent travel times. Historical seeds are reused; changes in random transition decisions prevent treating paths as coupled observations.

More dye outside the Gate is not automatically more accurate. Supported coastal occupancy, current export, first exit, return and outer-model loss have distinct interpretations. The previously rejected E3/E4 coastal current experiments remain rejected.

The 7.5-second restart path is only a finer numerical reference. Six-hour growth of centimetre perturbations is neither a Lyapunov exponent nor an uncertainty interval. Hourly deep-water samples do not exclude every event between samples.

## Reproduction

All cases use the declared compute limits: the primary replay service has four CPU equivalents and 10 GiB memory, under the aggregate eight-CPU/22-GiB research envelope. Cargo and numerical libraries use one thread; no CFD allocation is changed.

The public replay archive retains raw hourly output, exact specification reconstruction, compiled identities, source manifests and execution receipts. The public reproducer recomputes the published metrics without a native engine or the large retained forcing archive; fresh physical reruns require those separately hashed forcing files on compute.

The methods archive includes standalone shoreline reproduction, storage arithmetic verification, accepted old/new native evidence and the explicitly invalidated stale-build attempt. The shoreline reproducer confirms the five expected old failures followed by all 99 corrected compute tests and strict Clippy.

The combined source snapshot passes all 227 Rust tests, formatting and strict Clippy. Repository CI also rebuilds Python and WebAssembly, reruns the unchanged river benchmarks, checks UI types/build and verifies generated documentation and notebook evidence.

The main execution receipt records 8,003.817 CPU seconds and a 46.24-minute span from the first build through corrected scoring, with peak unit memory about 1.42 GiB. Across all 84 matched runtime pairs, repaired/baseline wall time has median ratio 1.0095 and range 0.9368–1.0850; no timeout or pathological slowdown occurs. Host load and cache differ, so this is an operational comparison rather than a controlled performance benchmark.

For the main replay, download every artifact named by its manifest into one directory and run python reproduce_public.py EVIDENCE --work FRESH_DIRECTORY (Python 3.12+ and NumPy). The separate audit/review.py repeats the arithmetic using only the standard library, with --public and its own fresh work directory.

For the supplementary restart experiment, retain its directory structure and run trajectory_diagnostic/reproduce.py FRESH_DIRECTORY. Its existing public reproduction verifies 451 archived file hashes, 779 scalar comparisons, all 24 initial states, 144 ledgers, 18 continuations and four source manifests.

The short-restart evidence retains a zero-case permissions failure and an incomplete decimal-coordinate attempt: sixteen completed cases and a seventeenth rejected because parsing changed the initial x coordinate by one ULP. Explicit IEEE754 bit strings preserve the desired diagnostic restart exactly. Production JSON handling was not changed.

## Record history

- 2026-12-05 · Recorded the completed analytical repairs, all primary/component replays, independent compute/public audits and supplementary exact-state restarts. Retained unsuccessful build, provenance and coordinate attempts, all sensitivity regressions and the mixed river results. Retain the verified core repairs without changing production timestep or current fields.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/particle-timestep-repair-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/particle-timestep-repair-20261205.json)
