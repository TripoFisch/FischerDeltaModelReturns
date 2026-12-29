# Ten previously unused current profiles and energy storage in an island wake

The first four experiments concern an instrument test. Each predicted pair was frozen before the target profiles were requested. The later weighting and event rules reuse the opened observations and are development checks. A separate experiment in a laboratory wake uses the measured horizontal mean throughout. It cannot establish the skill of a 14-day forecast.

## Reproducing the survey test

Restore the [earlier velocity study](../bay_tidal_vector_20261229/reproduce.md) and its dependencies including NOAA receipts and the frozen survey inventory. Retain its exact environment. Copy the new scripts into a fresh sibling directory named turn-transfer alongside tidal-vector and projected-tide. The scripts below use Python with assertions enabled, a scientific Python environment and one numerical thread. Obtain the original archived bytes for exact numerical reproduction. Public services can revise records. Each returned file must have the hash recorded in receipts.json. If re-requesting data, keep the present evidence separately and review differing hashes before interpreting any comparison.

```sh
export PYTHONPATH="$RESEARCH/build/tidal-vector:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B retrieve.py inventory
python -B retrieve.py history
python -B seal.py
sha256sum -c sealed.sha256
python -B retrieve.py targets
python -B judge.py
python -B alternatives.py
```

The test uses ten upward-looking current profilers. The survey list is the one archived with the previous screen. The first four stations around San Francisco share a launch date. The Puget Sound, Delaware and Savannah instruments each have two launches. An equal average of the three regional means therefore gives the same error as an unweighted mean of their six station errors. Missing observations stay missing. Paired coverage uses actual minutes and the original rule for shifted six-minute clocks. The hours field gives six minutes of nominal support per paired instant. Daily RMS requires at least 192 of the nominal 240 pairs. The first five days and last day use clock time rather than fixed sample counts.

The 28-day fit uses two adjacent 14-day historical intervals, neither overlapping the target. The final forecast archive contains predictions for every target minute so no measured target offset is needed. The seal hashes the forecasting and evaluation scripts, input hashes, training coverage and prediction digests from before the first target request. The original SHA-256 of sealed.sha256 is b9ab1d25c87debf340102f907a13359ace796faa1964d209d7a387db20a721f8. This is a local calculation receipt, not an independent time-stamping service. The compressed arrays and raw profile dumps are outside the repository. Digest verification requires an equivalent Python and numerical library environment.

The seven-frequency estimate is a linear fit to the same two components on the same earlier clock. The other field terms have their definitions in the earlier study. Joint estimates the two components independently using the combined tide clocks and slack weighting. Spin adds the signed area term. Accelerate and rate_orbit replace the quarter-cycle estimate in the turning force by the time derivative of the fitted tide, with one and two rotated vectors respectively. Interact uses the signed product of daily and twice-daily components. The two unreported auxiliary fits computed by the earlier routine are required by its internal checks and do not supply predictions to the scientific comparisons.

Velocity errors use m/s. Vector error is the root mean square horizontal distance between predicted and measured vectors over both layers. The 2 cm/s threshold requires the two layers to have opposite signs and both clear the cutoff. False alarms count predicted opposition without observed opposition. Opposite orientation is separately distinguishable from a signed hit. Missed turns carry 90 minutes. An adjacent confirmation uses a same-orientation pair exactly six minutes away. All target readings stay in the record. The alternate headings and reduced bin support are sensitivity checks. They cannot measure the sensor's calibration error.

The files beginning with extra describe the follow-up on all thirty now-open historical instruments. The two earlier groups are named noaa and transfer. The latest two are bay and external. None are an untouched test for the follow-up. The contrast weight is the variance of the fitted seven-period layer difference divided by that variance plus the variance of its residual. The other weights use the transverse coordinate or minor direction in the earlier profiles. The rehearsal holds the last historical week out of its initial 21-day fit. The additional event filters use only forecast positions, require the central sign, and never rewrite axial errors. The agreement diagnostic flags positions where joint and spin disagree. Its effect on each candidate is listed separately.

## Island wake calculations

Restore both UWA development records and the previous C++ and Python sources using the earlier guide. Do not open Run09. Use a fresh scratch directory as above. These commands need no network.

```sh
python -B column_cases.py build
python -B driver.py check
for s in 4 8
do
  for r in 24 21
  do
    python -B driver.py "$r" "$s"
  done
done
python -B column_cases.py collect
sha256sum -c scores.sha256
```

The final checksum check covers the numerical tables for all studies. The build script adds a local kinetic energy variable to each internal face in the same 24-level column. Let k denote its energy per unit mass, w its square root, L the mixing length and S the magnitude of the incoming vertical velocity gradient. A backward step on twice the time derivative of w uses L times S squared, minus w squared divided by L, minus the optional molecular rate times w. The positive quadratic root supplies a nonnegative viscosity L times w. In the next velocity solve the actual work removed by this eddy stress enters the energy budget. The new energy equals prior energy plus that work, divided by one plus the time step times the sum of the turnover and molecular loss rates. The molecular loss rate is viscosity divided by L squared. Check each stored change, cumulative release and the energy removed from velocity. The pressure impulse and molecular wall stress still have separate checks.

Compare the eight-substep runs with the four-substep results. Common and full use the original molecular rule. Open uses instantaneous mixing. Memory uses retained energy, molecular adds eddy decay by molecular viscosity and nearest changes the mixing length. The slab and bulk alternatives use different carriers with molecular decay. Zeros for storage in the earlier controls signify no unresolved-energy state. Timing penalties and threshold hits use the same masks and definitions as the previous tank records. This local closure does not advect turbulent energy between cells.
