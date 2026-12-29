# Where does the extreme velocity arise in the Eastern Scheldt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-jets-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A single interior opening produced almost 10 m/s in both events. This was neither a gate opening nor just an initial transient.

## Question

Halving the grid interval doubled one local speed even as the station heights improved. Does an artificial narrow opening, a barrier inlet, initialization or emptying flats explain the peak?

## Method

Replay the 200 m and 100 m moving-volume models at the prior 300 s step and 3 m cutoff with the three physical openings. Reproduce the archived levels, closure and flux controls before interpretation. Use the same measured boundary, no new measurements or tuning. Record every face’s maximum speed, high-speed duration, hydraulic area, depth and pressure response. Separate startup from scored peaks. Track the adjacent storage and momentum cells at the leading faces. Locate these features on the original depth survey with the three active inlets in view.

Report the number of distinct faces exceeding 4 and 8 m/s and nominal Froude number above one, maxima and spatial support. At scored peaks compute signed jump, local acceleration, friction contribution, source and neighbor volume changes, an independent pressure-equation residual and a nominal upstream and downstream head budget. Compare widths with the underlying 20 m samples and determine whether each leading edge has another hydraulic path. Diagnose any concentration of source flow or demand on a one-cell connection. Use width-weighted and volume-aware summaries to keep isolated numerical spikes visible without treating them as basin-wide currents.

## Measured

Keep the original solver as control only if the per-station stage RMSE and the peak face speed agree within 0.00001 SI units, and every archived conservation and closure check still passes. If a peak occurs only in spin-up, say so. Do not hide active-period failures under a startup exclusion. A nominal speed over 8 m/s or Froude above one is a diagnostic for this low-inertia model. It is not a calibrated physical speed limit.

## Results

All four repeated controls matched the earlier speed and paired station RMS values exactly. The 100 m grid's active peaks were 10.08 m/s on ordinary tides and 9.78 m/s during Storm Pia. The corresponding 200 m values were 5.07 and 6.21 m/s.

The same 40 m wide internal opening exceeded 8 m/s on 305 ordinary steps and 46 storm steps at 100 m spacing. Its peak during Pia occurred at 20:15 UTC on 21 December 2023, with the gates closed. The ordinary peak occurred with the gates open.

One end served 7.14 km² through a 122.6 m² opening, with a 3,200 m² deep core. At the ordinary peak it carried 1,236 m³/s. The 5.18 m implied velocity head exceeded the 1.10 m weighted head jump.

## Physics

The linear momentum balance closed but omitted advective acceleration. The concentrated demand from assigned storage is a plausible cause of the excessive calculated speed.

## Prediction

No measured velocity series validated these simulated peaks.

## Decision

Trace the assigned storage on the original survey before changing any hydraulic coefficient.

## Limitations

These are simulated depth averages on permanently mobile faces. There are no matching velocity gauges. A high speed could be real, particularly at a narrow inlet. Numerical consistency cannot validate a gate coefficient, a flow regime or the mapped position of a channel.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Trace the assigned storage on the original survey before changing any hydraulic coefficient.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-jets-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-jets-20261229.json)
