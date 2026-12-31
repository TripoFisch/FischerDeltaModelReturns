# How much of a current error is due to where we sampled the model?

At Martinez, the fastest part of the channel sits next to much shallower water. Keeping the two apart cut the estimated error. But the bathymetry at the instrument came from interpolation, and the same change made other stations worse. **No new velocity change is ready for use.** The next useful evidence at Martinez is a current and depth transect across the shelf break with the pier beam direction independently established.

## What the numbers mean

Each number below is the root mean square error of the horizontal current vector, in cm/s. Lower is better. The comparison uses NOAA PORTS measurements on a two-hour clock from 20 June through 16 December 2026, with the first seven days reserved for spin-up. The 180-day window contains 2,160 model times. The first half therefore has 83 scored days and the second has 90. Each available matched vector counts once. No gap longer than the three minutes on either side of a target was bridged.

The two source columns are the stored, depth-averaged NOAA analysis and that same analysis with Sturgeon's historical freshwater correction. A difference in their errors measures the cost or benefit of this specific adjustment. This is a historical exercise. It cannot establish who produced a better operational forecast. Neither method uses the original full-resolution, three-dimensional NOAA forecast.

| Meter | Paired times | NOAA mean | Sturgeon mean | Sturgeon with vertical mixing | NOAA with the same mixing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Martinez | 2,066 | 24.88 | 25.30 | 24.06 | 23.60 |
| Southampton Shoal | 1,717 | 12.74 | 13.86 | 14.08 | 12.90 |
| Oakland Outer | 342 | 20.74 | 20.81 | 20.65 | 20.57 |
| Oakland Inner | 2,053 | 13.96 | 13.97 | 13.40 | 13.39 |

The largest single gain from changing the vertical calculation was at Martinez. This instrument samples **horizontal ranges** at one height above the bed. Its other 31 ranges provide no independent verification of a vertical profile. Conversely, the downward-looking Southampton meter clearly detected vertical shear. The unsteady column reduced upper-to-lower contrast error there from 30.48 to 24.06 cm/s, yet the primary depth worsened. Stronger ebb mixing helped both northern stations but hurt Oakland Outer. The reversed wind direction also slightly beat the archive wind in all four standalone trials, so the tests do not identify wind as the missing cause.

## What the shore and channel changed

A cell-width section divided into four-metre strips gave 22.95 cm/s at Martinez with log shear and unsteady drag. Doubling the width gave 23.05. At Southampton the same tests gave 14.74 and 16.21. Surface stress and rotation combined with the full strip calculation gave 22.74 at Martinez. The 95% paired 14-day resampling range for the change from the coarse Sturgeon result was −2.73 to −2.39 cm/s. Relative to NOAA with the same operator it was −0.006 to +0.594. These intervals account for sampling days in blocks. They exclude uncertainty about the survey, beam direction and choice of experiment.

The nearest archived points are 90–288 m from the instruments. At Martinez, switching from the nearest velocity to simple interpolation raised error from 25.30 to 30.06. A shallow corner with 29.7% of the weight accounted for 92.7% of the increase in squared error. This is an algebraic attribution of the velocity difference, with no evidence that the shallow bed itself is wrong.

The next table compares two ways to represent a bank inside the actual instrument triangle. All columns include the same normalized log profile. The closed change uses six circulation modes that preserve both the triangle's average transport and the through-flow at every edge. The two halves show direct matched comparisons against the linear control. The arrows show different calculations over the same times.

| Meter | Measured bed area | Linear → closed | Earlier half | Later half | NOAA with same closed rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| Martinez, exploratory only | 21.9% | 28.33 → 30.07 | 28.79 → 30.52 | 27.90 → 29.66 | 29.52 |
| Southampton Shoal | 95.1% | 14.23 → 14.08 | 13.35 → 13.22 | 14.92 → 14.75 | 12.94 |
| Oakland Outer | 99.8% | 18.99 → 18.22 | 18.94 → 18.10 | 19.07 → 18.38 | 18.15 |
| Oakland Inner | 97.4% | 12.78 → 13.34 | 13.71 → 14.20 | 11.85 → 12.49 | 13.35 |

The 95% paired ranges for the difference from linear were +1.71 to +1.78 cm/s at Martinez, −0.17 to −0.13 at Southampton, −0.96 to −0.59 at Oakland Outer and +0.49 to +0.65 at Oakland Inner. Oakland Inner was within 0.01 cm/s of the uncorrected source even while it regressed relative to linear. Its tiny advantage over the source is not meaningful physical evidence. The simpler direct split reduced Martinez error to 23.23 but changed the normal transport along an edge by as much as 2.35 m²/s at a sampled point. It cannot be inserted independently into neighboring cells.

The independent two-band drag calculation on the shorter section gave 22.99 cm/s at Martinez, against 22.63 for the same treatment of the NOAA source. The first and second halves improved from 24.41 to 23.27 and 23.79 to 22.72 relative to the uniform lateral flow with the same log profile. No measured depth flags supported the shallow band on that section. The strict rule withheld all splits there and retained each unsplit baseline. Adding exchange between banks and the channel changed these scores only slightly.

## Evidence limits and provenance

- NOAA records 102 of the 104 requested station weeks. The missing two run from 20 November to 3 December at Oakland Outer. Its primary bin has only 342 paired vectors, so conclusions there need more observations. No meter was excluded because it disagreed.
- Data derived from the [NOAA Office of Coast Survey BlueTopo product](https://nauticalcharts.noaa.gov/data/bluetopo_specs.html). The map divides measured and interpolated cells using the source table's bathy_coverage flag. A zero contributor code alone identifies only one subset of interpolated cells. The tiles span very different survey ages and the elevations provide a research proxy only, unsuitable for navigation. All contributors in the retrieved tables carry CC0 licensing.
- For consistency with the Bay survey comparison the estimated water depth is 0.969 m minus elevation on NAVD88. This uses the Golden Gate mean water level throughout. It does not provide a local datum correction. Sensor depth for the observation operator comes from [NOAA deployment metadata](https://api.tidesandcurrents.noaa.gov/mdapi/prod/), independent of this proxy.
- The Martinez default location is 65.01 m from the pier along the inferred wet-side normal. Its chart pixel was interpolated from an older survey. Using the pier position itself instead raised linear error further to 31.77 cm/s without vertical shear. A separate measured transect would distinguish a true channel jet from a location error.
- Peak transport residuals were below 10⁻¹³ m²/s on constrained quantities. Preserving an integrated flux cannot establish correct velocities, tidal phase or intercell tangential continuity. No inferred adjustments are passed into the operational model.

## Reproduce the experiments

The registration order is [measurements](LAYERS.md), [profile](PROFILE.md), [sections](LATERAL.md), [wind](WIND.md), [element sampling](PATCH.md), [vertex accounting](AUDIT.md), [metadata](QUALITY.md) and [bank separation](SPLIT.md). The machine-readable reports use those same site identifiers. In split.json, strip1 is the nominal width and strip2 twice that width. triangle64 is the finer quadrature. closed2_log uses the degree-two polynomial multiplier with log shear. The _strict suffix denotes a fallback to the unsplit result where the stated support tests fail.

Use an isolated scratch directory containing the frozen archive under mesh-history with bay/sf-bay-delta/archive, mesh.npz, the published 20261230T2100Z geometry and store/fdmr.sqlite as in the [previous exchange study](../bay_exchange_20261231/EXCHANGE.md). The working directory is the repository root. Use the project Python environment with its native extension, NumPy, SciPy and rasterio. Point SCRATCH at the private parent of mesh-history. The commands use fresh data and output directories and stop on existing results.

```sh
set -eu
P=tools/validation/bay_current_layers_20261231
Q=tools/validation/bay_exchange_20261231
export PYTHONPATH="$PWD/$P:$PWD/$Q:$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
B="$SCRATCH/mesh-history"
D="$SCRATCH/layers219"
OUT="$SCRATCH/current-results"
mkdir "$D" "$OUT"
python -BPs "$P/profiles.py" "$D"
python -BPs "$P/atlas.py" "$D"
python -BPs "$P/tables.py" "$D"
python -BPs "$P/flowpack.py" "$B" "$OUT/flowpack.json" "$D"
for trial in column sections lateral wind patch audit quality split
do
    python -BPs "$P/$trial.py" "$B" "$OUT/$trial.json"
done
```

For an exact replay reuse the frozen public-source cache with matching checksums, since observation providers can revise historical data. Keep the three source acquisition calls separate from the offline scoring commands. The first acquisition is intentionally paced. Check the source checksums in flowpack.json, sections.json, audit.json and quality.json before interpreting any changed scores.
