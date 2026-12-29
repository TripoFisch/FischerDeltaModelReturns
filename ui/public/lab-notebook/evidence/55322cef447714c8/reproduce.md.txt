# Reproducing the layer motion experiments

Use the pinned Python, C++ and case setup from [the network and flume study](../bay_channels_20261229/reproduce.md) and the [independent velocity profile study](../bay_bed_observed_20261229/reproduce.md). The original source was ff65dbf725efdc0de619ea33758be256a3dae82b. The first study's public scripts were packaged in [the first checkpoint](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/825d8147939e07619869dcee93f412edddb2e60f). They are required here. Keep compiled libraries, observations and all intermediate arrays in separate disposable directories. The notebook supplies summaries and script references.

## Transport

Copy the public scripts in this directory to a new working folder. Preserve the first study’s setup, libraries, exact six reconstructed inputs and `PYTHONPATH`. Put that study’s directory of scripts first on the path. The route definitions, positions, clocks and pairing come directly from [the exchange test](../bay_channels_20261229/port_exchange.py) and [the scoring program](../bay_channels_20261229/regional_scores.py). The scoring wrappers use the same source with new experiment names. The original field must match every one of the 43 simulated stations on every timestamp. Use an empty output directory first. A later rerun must match its original seal file.

```sh
python -B cell_tests.py
python -B power_tests.py
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -B motion.py "$c"
    python -B power.py "$c"
done
python -B motion_score.py
python -B power_score.py
```

The synthetic tests include two paths dividing at one cell and meeting at another. The two flow layers each hold half the volume. Positive shear points from left to right at depth. A paired return at the surface moves the same volume back. An upward transfer at the receiving cell or a downward transfer at the source closes the water balance after all incident flows. A spatially uniform tracer must stay unchanged even if the velocity changes. Reversing the axis and both velocity signs must preserve the result. The shock and zero-flow checks use the same formulas.

The depth-mean network advances separately. The split step recenters the retained contrast on the new local mean and overturns an unstable profile. It omits downstream advection of that contrast in the mean step. No cell borrows extra water or an observed salinity to generate an inland flux. The second study's `ordinary` mode uses the same turbulent production as `paid` but no buoyancy cost. The `reverse` mode applies the cost and only moves the excess over throughflow when layers oppose. The `buoyancy` mode also accounts for mixing work but omits bed drag as a source of shear. The cumulative `work` diagnostic adds individual specific-energy changes and has no interpretation as joules for the estuary.

## Laboratory

Repeat the earlier memory experiment first. Copy its memory_run.py, memory-measured.csv and momentum dependencies here. Point `SCR` to a fresh folder with the same 105 water arrays and the verified thesis. Run `python -B stirring.py 3`. The script reproduces the control for case 4, checks synthetic phase and scale and uses the same endpoint definitions as the earlier laboratory experiment. Velocity normalization is based on the preceding complete tide and substeps are weighted by time. The first cycle retains the ordinary turbulence forcing. Arm 20 scales bottom stirring, 21 scales a speed derived from all layers and 22 changes its timing. The 35 maximum positions and the 32 observed minima and travel distances are reported separately in equivalent full-scale kilometres.

## Field profiles

Reproduce the [companion instrument study](../bay_bed_observed_20261229/reproduce.md) in a separate workspace, preserving `ST`, the study’s `out` directory with its checksums and the `raw` source folder. Run these commands from the new layer motion directory. The source download covers the historical pressure experiment only. No release or operational storage is needed.

```sh
export PYTHONPATH="$ST/out:$PYTHONPATH"
python -B fetch_contrast.py
python -B head.py
python -B energy.py
```

Compare the data bytes to [the receipts](conductance-receipts.json). These dates use the same fixed UTC−8 interpretation as the [CDEC adapter](../../../python/fdmr_adapters/cdec.py). The input is sensor 100, specific conductance at Martinez and Mallard Island. Exclude flagged and missing readings and values outside 1–60,000 µS/cm. The 25-hour estimate requires at least 20 hourly values and 80 quarter-hour values respectively. A four-hour window requires all four hourly values and at least 13 of 16 quarter hours. Each method within a study uses the same observation times. Between studies the paired coverage differs.

For 2013 NOAA data and the three USGS month groups, combine equal-thickness upper and lower halves of the supported bins. The sampled thickness can be much smaller than water depth. Bin eligibility is frozen from the first half. The mean measured current drives the shear calculation throughout. Use the observed signed bottom-minus-mean anomaly only for scoring. Near slack means a column speed below 0.05 m/s. A gap resets the shear memory. Reversal matches must have a unique direction and time within 90 minutes. Reject a match that crosses missing support. Report individual eligible and matched counts and the common matches before comparing errors. Mean absolute timing errors average station periods equally. The velocity measure averages the within-period layer RMS errors.

The density ratio is estimated as 0.00075 times the measured longitudinal conductivity contrast divided by 1,500. For the two-layer pressure drive multiply that ratio by gravity and the sampled thickness, then divide by four times the assumed longitudinal distance. This assumes the remote difference projects onto the direction of the sampled current. The test of vertical suppression estimates layer density contrast by the accumulated relative motion across that gradient. Cost per kilogram to mix a stable contrast is gravity times thickness times the fractional density difference removed divided by eight. This follows from the change in the two half-layer centers of mass. None of these observations establishes that the same contrast exists across every branch.

These runs used known historical forcing. The separate [forecast comparison](../bay_bed_observed_20261229/README.md) uses only earlier currents. Do not pool those two tests or label a field diagnostic as a forecast.
