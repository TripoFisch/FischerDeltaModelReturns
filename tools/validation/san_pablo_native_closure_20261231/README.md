# Private San Pablo current experiment

These are frozen research calculations. They cannot update a forecast, an operational field or a public score. Never run against a changing current symlink. Use read-only, private copies of the named issues. The source checkout needs Python 3.11+, the matching fdmr_py extension, the local python/ package, NumPy and SciPy. The hydraulic case depends on the survey in bay_strait_20261229 and the section solver and receipt verifier in san_pablo_native_20261231.

## Surface measurement limits

The prospective surface diagnostic is limited to one previously covered point of the NDBC West Coast 2 km product. [HFRNet processing notes, page 3](https://cordc.ucsd.edu/projects/hfrnet/documents/HFRNet_QC-RTVproc.pdf#page=3) describe the 3 km search radius used for a 2 km current map. A wet-area spatial average approximates that support. The original least-squares weights of the constituent radials are unknown. The exact-point result is retained to show sensitivity. UTC product labels are used without inferring the time window for each constituent radial. Treat hours as correlated. Provider masks and available geometry indicators do not constitute an independent sensor audit.

The control's own upper two metre layer is retained, with a depth-uniform velocity perturbation applied in the patch only. This barotropic assumption can be wrong, especially in wind or stratification. One radar pixel at the edge of the corridor cannot validate the 14-day depth mean, salt transport or shallow water. The NOAA current meters checked in support.py all fall outside the patch.

## Reproduction

The published experiment receipts refer to archived sources. A new run creates fresh output and a new timestamp. The checkers refuse unrecognized frozen forecasts. Do not backdate a reproduction or replace the archived receipts.

From this directory the steps for the original experiment are

    python checks.py
    python trial.py CYCLE VALIDATION_ROOT SECTION_PACKET NEW_CLOSURE
    python audit.py CYCLE FROZEN_CLOSURE PRIOR_NDBC NEW_CHECKS_JSON
    python run_shear.py CYCLE FROZEN_CLOSURE PRIOR_NDBC NEW_SHEAR
    python score_radar.py FROZEN_SHEAR LATER_NDBC NEW_SCORE_JSON

The cycle is the immutable 31 December 2026 01:15 UTC package with both versions. The section input is the 03 UTC forecast and adjacent receipt. Its Sturgeon velocity controls must be reproduced without error. PRIOR_NDBC is the previous provider inventory. LATER_NDBC is the next available frozen snapshot, on the same grid with matching status. No test writes to these inputs.

The first and second shear receipts differ in creation time and one program digest because an unused import was removed. All 47 forecast and numerical output digests matched, including the surface estimates, and the velocity checks were byte-identical. The later 03:44:49 UTC receipt is authoritative. It places the earliest permitted radar comparison at 05 UTC. No surface field is present beyond 23 UTC on this date. There is no extrapolation.

The original and face-only alternatives failed physical checks. The slope and combined approaches passed these limited checks. They all remain experimental. The exact transport format is private to the selected all-wet submesh and preserves the external fluxes of its carrier. It must not be emitted as ordinary nodal velocity. The sampled outer speed can jump even while normal volume transport remains continuous.
