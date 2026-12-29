# Tidal reach, stratification and side storage

Use the [Delft flume](delft-study.md), [hydraulic control](delft-flow.md)
and [field protocol](field-freeze.md) first. The 35 configurations are
distinct after removing repeated reference runs in the appendix. Only 32
have both extrema. A layer detector here uses exactly the same salt threshold
as the section detector. The authority for the threshold is the footnote
on printed page 32 of [Daniëls](https://repository.tudelft.nl/file/File_2aa49ae9-355d-4a69-95ea-150ffdabcd8d#page=46).
That note reports a concentration detection limit, without documenting
a vertical sampler in each test. Keep the depth comparison a sensitivity.
The reach errors in delft-diagnostics are mean absolute distances in
prototype metres. Columns nrmin and nrmax are RMS errors divided by each
corresponding observed reach before aggregation. They can disagree on
the importance of very short reaches. Equal-estuary and per-configuration
field summaries use kilometres.

## Building the test kernels

The notebook also exposes byte-identical cpp.txt copies. Compile each
as C++17 with -O3 -Wall -Wextra -pedantic -shared -fPIC and put the
shared library at SCR with the same stem plus .so, using the actual
.cpp suffix or the option -x c++. Only field, streams, momentum,
outer and pockets are needed for these extensions. The hydraulic
arrays come from rigter_depth. Use the original field tables
and the return study's controls before evaluating the outer cases.
Keep the original section grid and time step matched at every resolution.

For a column result named momentum-250-8-6-1.csv run
`python momentum.py 250 8 6 1`. The same convention applies to streams.
Multiple arm numbers can be concatenated. The arguments denote maximum
cell length in metres, vertical layer count, arm and limited second-order
flag. The zero-salt and no-contrast controls are available as
`python streams.py check` and `python momentum.py check`. Run each file
on its own scratch copy if using multiple workers. Regenerate the exact
matrix using the list of attached CSV file names. Rerun the complete
diagnostic aggregator with `python existing_checks.py`. For the 640-cycle
extension use `python settling.py GRID ARM START STOP`, with 1 through 32
on 500 m and 1 through 12, 13 through 19, and 20 through 32 on 250 m.
Use `python lateral.py GRID LAW` for the 160-tide lateral comparisons.
For the outer series run `python outer.py GRID TYPE BOXES RATE SET` where
the rate in the file name is 100 times RATE and SET is ALL or check.
Check includes fewer cases and is a convergence sensitivity only.
Use the 35-case set for direct statements about the original tank.
Failures remain in the raw tables.

## Interpretation

The tank's horizontal and vertical length ratios are 640 and 64. Time
scales by 80, so the respective diffusivity ratios for similarity are
5,120 and 51.2. The product of prototype shear velocity and depth scales
differently. Reducing the reference vertical coefficient by the square
root of ten recovers the tank-coordinate coefficient after accounting for
scaled Chézy roughness. This dimensional transformation does not make
turbulence in a tank identical to field turbulence. Compare arms 2 and 3.
Arm 4 instead evolves stress toward the instantaneous speed over a
depth and stress-dependent time scale. The streams model solves for
local shear without retaining momentum. The momentum model carries it
from the preceding step. In the latter, 5 applies the ocean floor-and-shear
response, 6 applies the stratification response with the distorted tank
stress and 7 suppresses only scalar mixing. Zero and one omit density
feedback. Bulk discharge is prescribed in these salt runs.
The [gradient Richardson number formulation](https://mpas-dev.github.io/files/documents/implicit_vert_diff_design.pdf#page=5)
is an analogy. It is not a measured turbulence record in the Delft tank.

All models in the ocean-side sensitivity use a half-prism outside the channel.
Type 0 is one well mixed volume. Type 1 keeps the same axial profile
through each box. Type 2 changes transport toward uniform flow at the
outer edge. Type 3 admits deep supply and exports near the surface.
Lateral replacement is a separate prescribed exponential rate. The tagged
return is checked against the unextended control at zero replacement and
one box. No sea current time series is available to identify this rate.
For the field table only 23 of 32 records survive all original hydraulic
and transport checks at 250 m in the reference no-extension treatment.
A lateral result with 22 is a different denominator. Guard code −7 means
a layer speed reached the 15 m/s guard. Do not hide it in a site average.
The alternative covariance length comes from integrating exponentially
decaying velocity memory multiplied by an oscillation at the imposed
frequency. Its result is a dispersion equal to the store-to-mobile ratio
times velocity variance times residence time divided by one plus the square
of frequency times residence time. A constant immobile volume with exchange
is a different model even at the same velocity and nominal time scale.
These simulations use idealized repeated tides. They are separate from
forecast skill in a particular season.
