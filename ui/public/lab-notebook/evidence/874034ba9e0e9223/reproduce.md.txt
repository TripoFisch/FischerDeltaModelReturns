# Reproducing the sampling, shear and parcel trials

These experiments use two separate workspaces. Keep the two Python paths separate because the archives have different readers named replay. Use one numeric thread per process. The earlier studies include the public input locations, release versions, case filters and checksums. Retain the original snapshots. Revised agency files can change a score.

## Velocity profiles and tides

Recreate the [profile study](../bay_bed_observed_20261229/reproduce.md) and the [earlier 14-day forecasts](../bay_tide_prediction_20261229/reproduce.md). Keep ST pointing at the former and place the latter in the projections directory below. RESEARCH is the root of a disposable workspace. Use the earlier USGS and NOAA inputs, new-profiles.json and the two saved issue score tables in that directory. Copy the four profile scripts below with timing.sha256 and spread.sha256 to a new working directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$ST/out:$RESEARCH/build/projections:$PYTHONPATH"
python -B cadence.py
python -B drag.py
python -B extra.py
sha256sum -c timing.sha256
python -B spread.py
sha256sum -c spread.sha256
```

* The forecast starts after 28 days of history. Only earlier profiles train the fit. The NOAA targets are four complete six-minute records at three Bay locations in 2013 and one Hudson location in 2019. The USGS comparison retains the earlier 27 eligible site-months on 13 issue dates in 2021–22. It continues to exclude two previously opened final tests, their overlapping histories and all of 2023. The 31 development records have already been examined. Nothing here is a new independent test.
* Positive velocity is inland. The lower and upper estimates cover equal halves of the usable instrument range. Equal and opposite changes leave that column mean unchanged to roundoff. This says nothing about the full channel discharge. An opposed sample needs both layers moving at least 2 cm/s in opposite directions. A turn is a different event, matched separately by direction and time. A missing turn costs 90 minutes. Times and velocity errors are in minutes and m/s. Day 14 and each weekly score require 80% coverage. The last-value control requires a complete profile immediately before launch.
* In verification.csv each event is one uninterrupted run of opposed six-minute samples. The single, short and long groups span one, two through four and at least five samples. The 15-minute sensitivity keeps two of each five samples, alternating 12 and 18 minutes. Only regular steps are used for the matcher. Counts per hour use the full 336 hours. A sum over all shifts oversamples the data. Use within-site phase averages and ranges. The mean sample fractions across all phases reproduce full-resolution fractions by construction. In training.csv every target remains at six-minute resolution.
* In drag.py the lower deviation from the common mean follows a regression on an offset, signed mean speed and delayed signed squared speed. Each state approaches its input by a fraction 1 − exp(−h) per step. The elapsed-time h uses a half or two hours. The distance h uses absolute speed times duration divided by the training RMS speed times an hour. Blend averages the time and distance rates for a one-hour time scale. Direction separates the two signs of stress. Three relaxation times are required after a training gap. A blank extra coefficient indicates a single stress term.
* In extra.py the tide is fitted first. For the stress tests the input column mean is the fitted tide on both sides of launch. Project out the seven frequencies and constant on the eligible training rows, then fit the remaining shear there. In the combined design the two signed columns sum to the distance column. An initial rank check caught that exact redundancy. The executable checks the identity and omits the redundant column. The path tests instead use the mean residual from the closest earlier paths. A suffix of 1 or 5 denotes percent of the eligible earlier observations. Every input time of a training path must fit within the history. No observed target velocity enters prediction.
* In spread.py take the same nearest 1% of three-hour paths. Compare residual mean and median, one nearest representative per 12.4206-hour interval from the start of training, and symmetric reductions in absolute corrected shear of 0.25 and 0.5 times the residual interquartile range. The agreement rule keeps only the part of the shear supported by the median and the time-based drag residual. Where their signs agree use the smaller absolute value, otherwise use zero. All methods use the same mean and the same criteria for counting opposition. Cycle blocks can split a single tide and the residual spread is not an instrument calibration.
* Score files retain paired dates, misses and timing. Summary changes are means of per-issue differences from the seven-frequency fit. The USGS intervals resample 13 issue months with replacement 5,000 times, keeping all stations from each issue together. They describe this reused sample, with no adjustment for the number of hypotheses. The NOAA dates are too few for an interval. The scripts repeat the earlier benchmark checks before producing the summaries. The local-hour effect of instrument averaging, fouling, vertical coverage and clock errors cannot be deduced from subsampling alone.

## Moving the contrast in the network

Use a separate shell with the [layer motion study](../bay_layer_motion_20261229/reproduce.md) transport environment. Use its six replay inputs, existing build/motion/motion arrays and published motion-seal.json under VAL/bay_layer_motion_20261229. Set VAL to the validation directory of the source checkout. Pass the previous network scoring and layer scripts on the Python path. Put drift.py, parcel.py, parcel_score.py and the new seal and checksum files in an empty directory.

```sh
export PYTHONPATH="$RESEARCH/build/round:$RESEARCH/build/motion:$PYTHONPATH"
python -B drift.py
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -B parcel.py "$c"
done
python -B parcel_score.py
sha256sum -c parcel.sha256
```

The old solution advances the column mean. The extra transport keeps the mass of a concentration anomaly multiplied by full volume as its accounting variable. Half that mass moves in one layer, with an exactly opposite change in the other. Interior transport uses the same linearly interpolated flow at each face. Channel-end inflow is unstratified in closed. Open blends the incoming layer anomalies at each junction over the larger of incoming and outgoing branch discharge. Unmatched water enters without contrast. Excess contrast leaves or mixes at the boundary. Limited uses this same rule and permits a circulation step only for motion against the depth mean. All and opposing are the two earlier fixed-cell comparisons. No part of the shear calculation changes the water solution.

The seal retains subcycles, maximum exported fraction, anomaly loss, local water mismatch, anomaly balance, mean salt closure and network budget. The mismatch measures the size of a discrepancy between prescribed volume change and integrated end flows relative to starting volume. Do not interpret it as a new water flux. The earlier route, layer depths, 43 measurements, alternate Port Chicago location and 8 excluded initialization gauges are unchanged. Conductivity errors are in µS/cm. The held and DSM2 comparisons use the same observations within each pair. The stricter comparison excludes the Port Chicago and Prisoners Point location ambiguities. Historical forcing and overlapping verification dates make these replays unsuitable as evidence of independent forecast skill.

## Self-generated density and straining

Use the same network shell. Add strain.py, straining.py, strain_score.py and the straining-seal.json and strain.sha256 files. Use the [Bay Point calculation](../bay_bed_density_20261229/README.md) as the reference for the physical decision rule. Do not put the separate Bay Point scripts on this Python path.

```sh
python -B strain.py
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -B straining.py "$c"
done
python -B strain_score.py
sha256sum -c strain.sha256
```

For a face oriented left to right define G as lower concentration on the left minus that on the right, divided by the distance between cell centers. The current lagged bottom velocity anomaly times G is positive if relative bottom motion is carrying denser water forward. Only this sign activates the stable switch. Reversing both the channel and the velocity leaves this test invariant. The vertical contrast used in the buoyancy frequency is the average of the two adjacent simulated contrasts after their transport. Lag the friction speed by the earlier turnover time, starting at its equilibrium speed. Apply the mixing length reduction to momentum and solve quadratic bottom stress implicitly, preserving the original return and salt relaxation. The comparison between stable and neutral isolates the switch. Relative to the older passage trial the friction, pressure input and time integration also differ.

Here the slope comes from modeled lower concentrations in neighboring cells. No measured salt profile or observed future velocity is supplied to this step. The underlying historical flow fields still preclude treating these as live 14-day forecasts. The split and reversal test exercises the circulation law itself. The previous parcel tests cover its additional transport step.
