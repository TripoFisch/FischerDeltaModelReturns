# Opposing currents in coastal surveys and a laboratory island wake

## Scope and preparation

This folder contains three separate tests. We froze every minute of the new coastal predictions before requesting observations for those minutes. We then used those opened records for exploratory hour-long events. Separately we examined numerical mixing in two laboratory records with measured forcing. None of these tests changes a public model.

Start with the [preceding study](../bay_energy_flux_20261229/reproduce.md) and its dependencies. Place this folder's files in a new empty scratch directory called `paired-survey` below the same build root. Keep originals separately for comparison. Use Linux with assertions enabled, C++17, a single BLAS thread, Python 3.11 or newer, NumPy, Pandas and SciPy. Set RESEARCH to the directory containing build and src. Include the earlier build directories `tidal-vector`, `projected-tide`, `wake-transport`, `current-transfer`, `bed-observed/out`, `cadence`, `projections` and `turn-transfer` on PYTHONPATH in that order. Leave the current directory first for local imports. Preserve earlier station receipts, raw inputs and the earlier two laboratory controls at their original paths. Leave Run09 and the reserved USGS periods closed.

## Coastal forecasts

Use the original NOAA CO-OPS survey catalogue from projected-tide. The receipt for each public request retains the address and byte digest. Do not replace an older file with a newer revision without describing the difference. The metadata catalogue itself was retrieved after deployment. The selection is retrospective, even though the signed velocities used by the model precede the issue. Clock times are UTC.

```sh
python -B retrieve.py inventory
python -B retrieve.py history
python -B seal.py
sha256sum -c sealed.sha256
python -B retrieve.py targets
python -B judge.py
```

Keep each input phase separate. The archive stores weekly profiles in raw and fitted arrays under frozen. For a private replay with identical input bytes restore raw and its receipts, respecting the same order. The target request step verifies the seal and skips unqualified histories. Reproduction hashes are for the stored bytes and the numerical environment used here. The digest of sealed.sha256 was copied outside the calculation and checked before opening targets on December 29, 2026, at 19:33:51 UTC. It was `b227c229f33f1ba6576cf53f72a13644e7e977f09d0cf417c080291d39492941`. This is a procedural record, without an external timestamp service.

Use 21 days of prelaunch profiles for the calibration fit. Apply that fit to the next seven days before launch and retain simultaneous signed errors at the two depths. Apply those errors without recentering to a new prediction using all 28 days. The earlier survey code defines station axes, the upper-bin exclusion, the layer averages and the rotated views. Each forecast minute has a prediction. Score only actual times with valid paired readings. A six-minute slot can move by a minute. Coverage requires at least 192 samples per nominal day averaged over the tested span. An omitted daily score indicates inadequate support.

The velocity table gives RMS along the station axis and RMS horizontal vector distance in m/s, averaging squared errors over times and layers before taking the root. Spin adds a signed turning term, interact uses a cross-product between tidal bands, joint fits the two components separately, clocks averages unweighted fits, seven uses seven tidal frequencies, and hold repeats the final scheduled observation. Neither sampled profile speed nor this tide reconstruction is whole-channel discharge. There is no same-quantity DSM2 counterpart.

For opposition at each threshold in cm/s, use three outcomes. The lower layer can exceed the positive threshold while the upper layer reaches the negative threshold, the reverse can happen, or neither. Sum the three squared probability errors per reading. Lower scores are better. Average within station and then equally across stations. Hits require the right direction. False includes sign errors. For six-minute calls, missed counts abstentions at observed events, with wrong directions separate. Reliability bins start at 0, 1, 2.5, 5, 10, 20, 40, 60, 80 and 95 percent. Expected is the sum of the two opposition probabilities over the bin. The central 90% range is for one layer at a time. Both is the fraction of times both layers fall in their marginal ranges. The interval score adds twenty times the distance outside the range to its width. Do not treat nearby minutes as independent replications.

## Exploratory hourly comparison

```sh
python -B hourly.py
python -B step.py
python -B drift.py
```

These questions were registered after inspecting the six-minute result. They retain the original launch, prelaunch histories, probability classes and thresholds. An event is the first same-direction pair of adjacent six-minute readings showing opposing speeds of at least 2 cm/s in both layers. Use only hours containing exactly one valid paired reading in each of ten consecutive six-minute slots. The predictions use the opening minute of each slot. Historical residual paths must have exactly six minutes between successive readings. Adjacent paths overlap. A sequence forecast samples whole paths, shuffled forecasts preserve each pair but disrupt their time order, and a constant offset uses the first pair throughout.

Rank uses the full-fortnight count of hours flagged by the deterministic turning estimate. Rate uses the rounded expected count from the historical frequency. Counts are fixed before matching eligible target hours. A ranked probability uses the larger of the two directional chances. In the rate control, the point forecast uses the strongest two-sample minimum over both required layer speeds. Negative direction wins ties. Zero probability is never flagged. Check retained counts before comparing hits. Hourly missed includes wrong signs. The Brier column always scores the underlying probabilities or point calls before ranking. Only counts change with the alert rule.

For the phase test the time derivative of the calibration prediction is calculated in m/s per minute. Least squares across the two layers and ten slots estimates a single time shift for each path. Limit that shift to 30 minutes either way and retain the mean remaining error by layer. The model curve is interpolated between launch-relative minutes, clamping only at the forecast endpoints. This tests timing as a mechanism for coherent errors, without assigning them to the gauge. Earlier sites were already opened for other studies.

## Observation sensitivity

The drift script fixes the predicted velocities, probabilities and reference forecasts at the primary settings. Rotate only the observations, change their depth coverage or use the previous or next valid reading under the same support requirement. The reported difference is the probability loss of the paired forecast minus the loss of the reference. Negative values favour the paired forecast. The worst bound allows a different measurement choice at every time and for each comparator. This extreme bound does not estimate the probability of a fault. The omission test removes each forecast day in turn without changing the fit.

## Laboratory transport

```sh
python -B column_cases.py build
python -B driver.py check
python -B transposition.py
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

Use the two public development records by Paul M. Branson at the University of Western Australia, [DOI 10.26182/wzfp-n564](https://doi.org/10.26182/wzfp-n564). The existing projection enforces a prescribed column mean and continuity. The laboratory result is conditional on the measured velocity during each test. Retain the original analysis clocks, complete-column rule, near annulus and image quality filters. Errors are for the lower-layer velocity minus the sampled mean in the main flow direction. The earlier study defines the one-to-one timing test. Laboratory cuts are fractions of the imposed speed.

The common control carries momentum at one velocity through the depth. Full also transports it with the local velocity anomaly and the compensating vertical water flux. Sharper modifies only the common control. Horizontal, vertical_only, together and component change the full carrier. The first three use the shared bound and the last limits each component independently on both face types. The controls are compared with the earlier score and turn tables.

The limiter adds equal and opposite corrections on interior faces, constrains the two velocity components to prior neighbour bounds and scales the corrections together to bound total kinetic energy after transport. Donor loss and avoided loss accumulate in m²/s² per layer averaged over the grid. Energy gain is the largest excess per step above the boundary-adjusted budget, before restoring the measured column mean. Pressure work and bed friction are separate. The energy bound is global and does not enforce a local turbulence law. Transposition reports four failed synthetic variants without running those failures on the tank data. The accepted numerical kernel retains the strict assertion. The serial commands reproduce the independent cases run in parallel, using the same initial data and scoring routines.
