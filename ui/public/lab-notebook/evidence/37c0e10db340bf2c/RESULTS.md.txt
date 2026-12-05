# Bay-owned nearshore currents: the omitted comparison

The offshore comparison omitted the near-Gate water because that water belongs
to the Bay mesh. Radar was available: all **17,755 finite near-Gate vectors,
59 observed cells and 336 hours** fall within the actual serialized Bay mesh;
the coastal mesh contains no grid cell in that region. No Bay pair is removed
by the declared wet-depth or finite-model-field checks.

![Bay/coast ownership and observed radar support](evidence/ownership.png)

This closes a material validation gap. The retained dye controls put most
outside-Gate dye in Bay-owned nearshore water; outside the physical Gate is
not the same as being in the coastal model. It also reveals weak near-Gate
surface-current agreement. Correcting only the farther-offshore carrier will
not address every weakness in the water carrying these plumes.

## Frozen comparison

The plan was frozen before these new scores. Both Bay branches use the same
fresh immutable NCSS archive as the offshore contest, exact radar physical
coordinates and the actual serialized owned Bay topology. The original
`bay_used` mapping has 8,170 unique source indices. Source-to-serialized XY
differences are at most 0.07071 m; bed rounding is at most 0.005 m. The cubic
source lon/lat-to-XY fit has a maximum node residual of 0.07058 m.

The first existing depth view, surface 2 m, is primary. Depth-mean carrier
scores are retained as an explicitly mismatched-depth diagnostic. There is
no top-level Bay velocity in the frozen source archive, so no top-level result
is invented. “Raw” means retained/remapped SFBOFS, not unprocessed native-grid
solver output. There is no WCOFS extrapolation into unsupported near-Gate cells.

All regions, blocks, finite/wet masks, zero-current and observed 24-hour-repeat
baselines, direction/correlation definitions and time-operator sensitivities
were fixed in advance. Repeat observations are calculated on the full radar
clock before cropping the 336-hour model window. No coefficients, lag, filter
or display sampling were fitted to the resulting scores.

## What the scores show

Vector RMSE below is in m/s; lower is better. Every row has identical support
for its branches. Counts and errors should not be compared across the two
tables as if the observations were identical.

| Primary instantaneous surface-2m panel | Pairs | Raw SFBOFS | Corrected Bay | Zero current |
| --- | ---: | ---: | ---: | ---: |
| All sampled Bay-owned water | 66,760 | 0.29920 | 0.29997 | 0.27112 |
| Near Gate, combined | 17,755 | 0.40099 | 0.40257 | 0.38584 |
| Near Gate, inside physical Gate | 4,366 | 0.49179 | 0.49513 | 0.32900 |
| Near Gate, outside physical Gate | 13,389 | 0.36655 | 0.36738 | 0.40265 |
| Pacifica/Half Moon, Bay-owned part | 11,403 | 0.18719 | 0.18674 | 0.21107 |
| North coast, Bay-owned part | 1,663 | 0.64535 | 0.65287 | 0.37914 |

| Same panels on exact repeat-common support | Pairs | Raw SFBOFS | Corrected Bay | Zero | Observed 24h repeat |
| --- | ---: | ---: | ---: | ---: | ---: |
| All sampled Bay-owned water | 62,867 | 0.29377 | 0.29450 | 0.26794 | 0.22584 |
| Near Gate, combined | 16,746 | 0.38680 | 0.38836 | 0.37878 | 0.26743 |
| Near Gate, inside physical Gate | 4,364 | 0.49181 | 0.49515 | 0.32899 | 0.19245 |
| Near Gate, outside physical Gate | 12,382 | 0.34220 | 0.34288 | 0.39484 | 0.28926 |
| Pacifica/Half Moon, Bay-owned part | 11,382 | 0.18714 | 0.18669 | 0.21103 | 0.20181 |
| North coast, Bay-owned part | 1,244 | 0.70658 | 0.71490 | 0.40106 | 0.27210 |

The strongest concern is the sampled water **inside the physical Gate**.
The primary corrected surface field is worse than zero current in every
declared block there. That is not a claim that zero flow is physically correct;
it demonstrates that this surface-current product does not beat a trivial
vector-error baseline on this observational support. Near-Gate pooled
correlation magnitude is about 0.66, but that alone does not establish small
errors or a correct transport field.

The corrected and raw Bay errors are close. Removing the existing correction
does not remove the main near-Gate error: raw surface-2m RMSE is still about
0.401 m/s on the combined primary mask. Conversely, the Bay-owned Pacifica/Half
Moon part performs better than zero and the repeat baseline; the small
raw-to-corrected improvement is consistent across its five blocks. The north
coast Bay-owned panel is poor but has only 13 observed cells, or nine on its
repeat-common mask. The outer-shelf region has no Bay-owned support and remains
explicitly unscored here.

Fixed time-operator sensitivity does not erase the near-Gate weakness. On the
same stricter 16,340-pair adjacent-hour mask, corrected surface-2m RMSE is
0.38730 instantaneous, 0.37734 for the centered-hour mean and 0.38949 for the
preceding-hour mean, versus zero current at 0.37571. All three are reported;
the centered interpretation is not retroactively chosen as the primary score.

The depth-mean near-Gate error is smaller (0.35514 m/s on the primary mask),
but approximately upper-metre radar does not validate a depth-mean carrier.
Layer mismatch, unresolved radar footprint and current shear, time convention,
raw source dynamics and remapping remain distinct hypotheses to diagnose.

## Checks and decision

Four analytical contracts pass before scoring. An independent reviewer imports
no producer metrics and reproduces all 18,792 direct count/error checks across
three Gate partitions, every block/region and all time operators, with maximum
difference 1.23e-15. Every raw/control paired vector is independently rebuilt
from the frozen source through `bay_used` and the serialized geometry with
zero difference. Observation bytes, exact prior-day repeat, wet masks and Gate
classification also agree exactly. Correlation and direction metrics are
explicitly outside that independent arithmetic review.

The public-only reproduction checks all 48 payload identities and 32,405
reported scalars, with maximum difference 4.98e-14, and reconstructs all
ownership, Gate partition and coverage stages without external forcing or
network access. The observational run took about 4.13 CPU seconds and 521 MB
peak memory under the declared capped slice. The figure was rendered with
local NumPy/Matplotlib and visually inspected; no production UI was changed.

Retain these panels in the permanent contest. Prioritize the near-Gate Bay
source/operator/phase and geometry diagnosis alongside the offshore conservation
work; do not tune faster dye flushing or assume a coastal correction can repair
Bay-owned currents. The separate physically rejected coastal candidate remains
unscored and unpromoted. No carrier or default is changed by this experiment.

These are reused retrospective dates, not independent forecast holdouts.
The radar mask retains finite vectors and available quality metadata without
a new score-selected quality threshold or full QARTOD assertion. Radar/source
assimilation dependence, surface-depth mismatch and spatial averaging require
care. The shared radar request box also does not cover the entire Bay/Delta.
This is evidence of a material current-validation weakness, not proof of a
particular dynamical cause or validation of an observed dye plume.

## Supplemental source and one-hour operator audit

A read-only check of the retained original SFBOFS template at **25 November,
15:00 UTC** confirms east/north m/s components, the UTC epoch and uniform sigma
layers. Byte-range reads exactly equal HDF5 reads. Re-extraction reproduces
the frozen cached u/v/level and both views bit for bit; independently written
physical-metre surface overlaps agree within 2.96e-8 m/s. No extraction,
component-swap, unit or clock defect is demonstrated for this retained hour.
The inspected source and cache identities are in the
[source audit](evidence/source-operator/source-operator-audit.md).

A separately frozen **one-hour remapping diagnostic** retains all 420 original
Bay-owned radar locations. Four have no native containing face, all without
radar at this hour; no observed point is excluded. At the 52 finite near-Gate
locations, coarse-2m minus original-containing-face-2m vector RMS is
**0.021882 m/s** (13 inside Gate: 0.028784; 39 outside: 0.019033). The native-face
2m-minus-top-layer difference is 0.005727 m/s. These are operator differences,
not errors against observations; no observed velocity values, fitted lag,
rotation or gain are used. They cannot be subtracted from or attributed to
the differently supported 14-day RMSE. All 420 records and exclusions are
retained in the [one-hour report](evidence/source-operator/one-hour-remap-results.md).

Two distinctions remain necessary: “raw SFBOFS” includes our area-patch
coarsening and interpolation, and the nominal 2m view uses the whole top
source layer where that layer is thicker. A small coordinate inconsistency
also exists in native transport: source true-east/north components are used
as projected x/y displacement (approximately 0.279-degree basis difference
near the Gate). It does not explain the raw radar discrepancy, because that
comparison already uses the true-east/north components. No coordinate repair
or predictive gain is claimed here.

The [compact supplement](evidence/source-operator/source-operator-supplement.tar.gz)
contains the frozen one-hour plan, retained source metadata, exact cache
parity, 420 point records, executed probe and offline reproducer. Offline
support/arithmetic reproduction checks 144 scalars to 3.47e-18; this is not a
second independent original-NetCDF decode. The original contest archives,
manifest, scores and conclusions above remain unchanged. Reproduction
commands are in the README.
