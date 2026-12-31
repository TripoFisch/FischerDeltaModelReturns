# Does the historical Bay current field carry the Delta’s freshwater to sea?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-exchange-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Averaging water velocities onto mesh points had lost part of the flow at the inland opening. After repair, the estimated mean flow points seaward. The original coarsened NOAA currents still fit four local instruments better.

## Question

Did the historical water-age calculation actually add the prescribed flow at the two open boundaries, and how much did the repair change the current seen by instruments and parcels?

## Method

Reconstructed the 2,160 two-hour intervals from 20 June through 16 December 2026. All 8,170 mesh points matched the archived geometry. Checked boundary direction, interpolation, phase, moving water depth and the computed flow at Benicia, Carquinez, Richmond and the Golden Gate.

Compared a single scaling factor, restored boundary velocities, a fresh finite-element solve at each water level and several pressure approximations. The deployed forecast solver already treats its boundary separately. This study concerns only the earlier record used to estimate water age.

Tested seven and nine precomputed pressure profiles against independent later dates. Then replaced the advance selection with a library built in time order from this mesh alone. Each new replay starts empty. A pressure error bound, a check on ocean reactions and checks on the range and wet connections determine when to solve from scratch.

Compared current vectors from four NOAA PORTS instruments with simultaneous depth-average currents at the nearest mesh nodes. Used the real-time reporting bin in each case and averaged the two readings bracketing the model time by three minutes. Also checked half-hour shifts.

Repeated the parcel calculation with 500 virtual parcels per bay for two matched random seeds, ending at 21:00 UTC on 30 December. Kept the published days identical in every run.

## Measured

Flows are in cubic metres per second. Positive flow enters the Bay from the Delta. The daily CDEC net Delta outflow index is a water balance used to drive the reconstruction.

Current errors are root mean square differences of the east and north vectors combined, in cm/s. A smaller value is closer to the meter. These comparisons use historical analyses.

## Results

The source archive carried an average of 1,031 m³/s inland after tidal averaging. The sign persisted at Benicia and under independent time sampling. Reversing the order of edge endpoints left the answer unchanged. Varying water level accounted for only 12 m³/s of the mean transport.

The previous calculation requested an average addition of 1,205 m³/s. At still depth, each requested cubic metre per second delivered just 0.671 at the inland opening. After the old correction the average still ran 140 m³/s inland. The repaired reconstruction carried 172 m³/s seaward, close to the imposed daily average of 173. On covered dates the root mean square mismatch with the daily index fell from 354.2 to 42.7 m³/s. Tidal filtering smooths short-lived changes.

Rescaling the entire velocity correction repaired the inland opening and missed the ocean target in every frame. Correcting the boundaries alone preserved the interior meter readings, but failed a straight-channel check as water levels changed.

Nine pressure profiles from the first half reproduced the full pressure solution in the second half within 0.012 cm/s across the mesh. That method uses later information within its training period. The retained method instead learns only from the current and earlier water levels, including its first frame.

In the runner trial, 1,891 frames used projected pressure and 269 used fresh solves. Peak relative pressure error in the energy norm was 0.341%, within the 0.5% limit. The largest volume errors in the written files were 0.00041 m³/s inland and 0.00741 m³/s at sea, both within tolerance. The pressure step took 6.99 CPU seconds against 26.48 for fresh solves in the same run. The earlier static approximation was cheaper and failed the discharge check.

At Martinez the source NOAA archive, previous correction and repair respectively missed by 24.89, 25.44 and 25.31 cm/s over 2,150 matched times. At Southampton Shoal they missed by 12.72, 13.85 and 13.82 over 1,779. At Oakland Outer Harbor the errors were 20.59, 20.65 and 20.65 over 362. At Oakland Inner Harbor all three rounded to 13.99 over 2,137. The unadjusted archive was closer at all four sites.

Across the two seeds, 18.5% of San Pablo Bay parcels traced back to the ocean, up from 14.6%. The share that reached the inland network fell from 70.7% to 65.2%. The rest stayed inside longer than the 193.9-day window. The median time for the ocean subset remained near 41 days. A change in origin shares alone cannot establish a more accurate age.

## Physics

The archived correction delivers its specified additional discharge at the two boundaries. The pressure error bound was independently checked against fresh solves. Interior flux errors remain.

## Prediction

Historical current errors improved slightly at two meters relative to the old correction. The coarsened source archive remained closer at all four stations. No forecast improvement was demonstrated.

## Decision

Retain the bounded sequential pressure repair for historical water-age reconstruction. Keep it outside the issued forecast path. Next examine internal transport across the Golden Gate and resolve the meter depths before using these observations to choose forecast physics.

## Limitations

The reference flow is prescribed. Its agreement tests the implementation. The centered tidal average and measured daily flow use later information and belong only to historical analysis. A causal pressure library does not turn the archive into a forecast.

The numerical budget follows the runner’s midpoint definition. Integrating a linearly varying speed times a linearly varying depth gave a different total. Interior sections also retain residuals. At the Golden Gate the added transport averaged 293 m³/s less than at the inland opening, similar to the direct wet solve. Exact local conservation remains unresolved.

The meters sample individual bins. Martinez measures toward the channel at a range of 65 m. The other three bins lie 4.3–6.71 m deep. Their model nodes are 90–288 m from the instrument locations. The measurements include gaps, especially in Oakland Outer Harbor. The small changes between corrected currents are too small to establish a forecast gain.

## Reproduction

Use a private copy of the 20261230T2100Z Bay mesh, the archive and CDEC DTO series. Run qdiag.py with the frozen data root and a fresh JSON path. Run recovery.py with those arguments and a separate path to the compressed meter extract. Use ports.py on its containing directory and check_meters.py on that directory and a new JSON path. Station response checksums are in the meter results.

Run precision.py, basis.py and one.py against the same root and separate JSON paths. The meter directory is a sibling of the data root named meters219. Run causal.py twice, passing 2 and 4 as the last argument. The registered plans give the held periods and decision criteria.

Use replay.py, qualify.py and age.py for the final checks. The original age run used revision 5cd053e64. The intermediate repair used just the trace reconstruction in recovery.py. Keep the raw archive and station cache outside source control. A separate synthetic run exercises short histories, a changed future tail, unfamiliar depth, a blocked water path, an extreme water level and a singular reduced matrix.

## Record history

- 2026-12-31 · Registered the transport audit after a negative long-term mean appeared in the operational log.
- 2026-12-31 · Registered two boundary reconstruction alternatives and a full finite-element comparison after the historical discharge check revealed the missing flux.
- 2026-12-31 · Registered precision and interior checks after two of the rounded sea-edge fields narrowly missed tolerance.
- 2026-12-31 · After checking the written velocity files, registered a paired water-age comparison with unchanged release locations.
- 2026-12-31 · Registered a separate pressure projection test to recover a uniformly raised channel’s interior discharge and preserve both open boundaries without thousands of pressure factorizations.
- 2026-12-31 · Registered a single-mode pressure check after the uniform-channel algebra showed that a frozen interior cannot track a raised water surface.
- 2026-12-31 · Registered a sequential pressure library and an energy error bound to address startup, limited history and transfer to unfamiliar geometry.
- 2026-12-31 · The sequential solver passed its short-run and depth-change checks. Registered a wider condition-number limit after the first guard sent almost half the ordinary tides to fresh solves.
- 2026-12-31 · Registered the sequential half-percent correction for runner tests after it passed all 2,160 historical discharge checks, with a peak independent pressure-energy error of 0.341%.
- 2026-12-31 · The candidate passed the paired boundary checks, short and exceptional cases, the 180-day file replay and 162 adjacent tests. Retained the historical repair only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-exchange-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-exchange-20261231.json)
