# Rebuild the moving-shoreline experiment

## Check the archived numerical evidence

In a copy of this directory with Python 3.11 or later and NumPy run `python quickcheck.py`. Compare with [the saved output](checks.txt). It verifies the five staged SHA-256 manifests and the 24 complex frequency responses, checks 1,344 water and power balances, and recomputes the primary errors from [per-launch counts and sums](issue-sums.npz). The [index](issue-sums.json) links those sums to each report. [File identities](sources.json) include the earlier code and data references. No agency observations are included in the frequency responses or the aggregated sums.

The [private bundle inventory](bundle.json) includes route matrices, area and opening coefficients, reconstructed main tide fields, earlier resistance and exact matched observation arrays. Protect those arrays with the original archive. The current fields and level controls use identical earlier inputs to [the shoal study](../bay_shoal_20261229/reproduce.md). Neither pressure nor river forcing was refitted here.

## Prepare a separate historical replay

Keep original files intact. Start in the [Bay survey environment](../bay_prism_20261229/reproduce.md). Restore the extended and short bed arrays, both pressure grids, survey mask, station registry and fit archives. The predecessor [resistance experiment](../bay_shoal_20261229/reproduce.md) supplies `compound` for 600 m and `compound300` for 300 m, including the prior-year resistance arrays. Regenerate those using `shoal_modes.py` in a separate workspace or restore the four hash-matched arrays from `shoal/` in the private bundle. Its inland discharge experiment is not a dependency.

Use a clean study copy with all seven plans, source scripts, [the original route lock](paths.sha256) and [its extent correction](domain.sha256). The code guards existing reports. Set `V` to the validation directory and `RESEARCH` to the isolated run root. Use LF text files. Recreate each later manifest **before** the next stage because recorded elapsed seconds in trial reports can differ between machines. Preserve the archived locks for comparison.

```sh
set -eu
export PRISM="$V/bay_prism_20261229" ATLAS="$RESEARCH/build/prism"
export SHOAL="$V/bay_shoal_20261229" BANK="$RESEARCH/build/shoal"
export SS="$V/bay_intertidal_20261229" ST="$RESEARCH/build/intertidal"
export PYTHONPATH="$SS:$SHOAL:$PRISM:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$ST"
cd "$SS"
sha256sum -c paths.sha256
sha256sum -c domain.sha256
python bay_extent.py
sha256sum capacity.py paths.sha256 domain.sha256 paths.json domain.json > capacity.sha256
python capacity.py check
python capacity.py 2022 2020
sha256sum wetland_wave.py shore_modes.py capacity.sha256 analytic.json area-*.json > waves.sha256
python shore_modes.py check
for epoch in 2022 2020
do
    python shore_modes.py "$epoch" standard drain wet delay joint direct \
        standard300 drain300 wet300 delay300 joint300 direct300
done
sha256sum coast_scores.py waves.sha256 tanks.json trial-*.json > score.sha256
python coast_scores.py
python quickcheck.py
```

The original invocation of [route.py](route.py) alone stopped at the short survey's western-edge assertion before producing output. Keep [the recorded exception](domain.json) and use [bay_extent.py](bay_extent.py) for the actual reconstruction. It checks overlap and restores the correct open-segment rule. All six initial plans preceded the first geometry trial. The [extent correction](intertidal-domain-plan.md) preceded the successful route assignment.

## What to verify in the equations

- [Route assignment](intertidal-wetlands-plan.md) expands each assigned front to the four shared edges. Its queue takes the lowest pass first, then the shortest offered route, then the lowest owner ID. A settled parcel keeps its owner. Independent connected components verify every stated threshold. The method does not optimize travel time through the flat.
- [Volume response](intertidal-capacity-plan.md) uses the 2020 or 2022 synthetic tide from M2, N2, S2, K2, K1, O1, P1 and Q1. In [capacity.py](capacity.py) each pixel contributes its area times the covariance of level and positive water depth divided by level variance. Summing the clipped columns and repeating on interleaved hours checks the shortcut. A gated or embanked reach smaller than 60 m can escape the survey.
- [Drainage](intertidal-empty-plan.md) and [flooding](intertidal-flood-plan.md) affect pressure storage only. The wet channel mouths, horizontal sections, rotation, drag and outgoing eastern boundary stay fixed.
- [Delay](intertidal-delay-plan.md) divides each added area by one plus i times frequency times filling time. Filling time equals the effective new area divided by the sum of the mean opening width times shallow-water wave speed over the local contacts. The [saddle experiment](intertidal-lateral-plan.md) adds equal and opposite transfer between unlike owners. It uses half the contact width times the earlier average wave speed above the higher sill. No existing core-to-core face is repeated. [The implementation](wetland_wave.py) checks delayed water storage and dissipated work separately.
- [Wave reconstruction](shore_modes.py) enforces agreement with proposed changes disabled before running the five variants on the same 56 constituents. [The replay](coast_scores.py) verifies identical dates, prior coverage, matched measurement counts and earlier control errors before applying the [published tests](stations.md).

These are repeated development windows with earlier-only forecast features. The calibration phase is a model-derived estimate. Precise wet and dry fronts, real subsurface connections, storm-dependent changes and discharge at the Delta interface require additional observations.
