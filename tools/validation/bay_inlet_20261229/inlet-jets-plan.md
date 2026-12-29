# Where does the extreme velocity arise in the Eastern Scheldt?

Halving the grid interval doubled one local speed even as the station heights improved. Does an artificial narrow opening, a barrier inlet, initialization or emptying flats explain the peak?

## Design

Replay the 200 m and 100 m moving-volume models at the prior 300 s step and 3 m cutoff with the three physical openings. Reproduce the archived levels, closure and flux controls before interpretation. Use the same measured boundary, no new measurements or tuning. Record every face’s maximum speed, high-speed duration, hydraulic area, depth and pressure response. Separate startup from scored peaks. Track the adjacent storage and momentum cells at the leading faces. Locate these features on the original depth survey with the three active inlets in view.

Report the number of distinct faces exceeding 4 and 8 m/s and nominal Froude number above one, maxima and spatial support. At scored peaks compute signed jump, local acceleration, friction contribution, source and neighbor volume changes, an independent pressure-equation residual and a nominal upstream and downstream head budget. Compare widths with the underlying 20 m samples and determine whether each leading edge has another hydraulic path. Diagnose any concentration of source flow or demand on a one-cell connection. Use width-weighted and volume-aware summaries to keep isolated numerical spikes visible without treating them as basin-wide currents.

## Evidence and decision

Keep the original solver as control only if the per-station stage RMSE and the peak face speed agree within 0.00001 SI units, and every archived conservation and closure check still passes. If a peak occurs only in spin-up, say so. Do not hide active-period failures under a startup exclusion. A nominal speed over 8 m/s or Froude above one is a diagnostic for this low-inertia model. It is not a calibrated physical speed limit.

## Calendar and protection

Use the 2019 Rijkswaterstaat bed, water-level source files and numerical methods already archived by the Dutch and Zeeland studies alongside Sturgeon 2.1.3. Use only their familiar continuous ordinary and Storm Pia development records. Their original interval with incomplete spin-up remains excluded. Never load the recent independent transfer records in tuning. Request no new observations. No 2025, C97 or other protected campaign. Keep original plans and outputs intact. No changes to production, deployment or public scoring. Run all numerical comparisons on the designated research guest.

## Limits

These are simulated depth averages on permanently mobile faces. There are no matching velocity gauges. A high speed could be real, particularly at a narrow inlet. Numerical consistency cannot validate a gate coefficient, a flow regime or the mapped position of a channel.
