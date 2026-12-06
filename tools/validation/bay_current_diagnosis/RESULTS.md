# Bay near-Gate diagnosis: what the comparisons rule out

No Bay current repair is admitted by this study. The experiments narrow the
problem without fitting a gain, sign, lag, depth or mask to improve a score.
All dates are exposed retrospective development evidence; none establish
as-issued forecast or observed dye skill.

## Error is mainly tidal, rather than a steady offset

On the unchanged 2 km radar comparison inside the physical Golden Gate, raw
upper-2 m SFBOFS has vector RMSE 0.491794 m/s over 4,366 pairs. Its MSE of
0.241861 decomposes into per-cell mean error 0.014273, projection onto the fixed
M2/S2/K1/O1 tidal columns 0.206729, and remaining error 0.020859 m²/s². The tidal
component is 85.5% of MSE. This is a descriptive error decomposition, not a new
fitted predictor. Eleven of thirteen cells have descriptive M2 model/radar
amplitude ratios between 1.79 and 3.21. Most phase differences are small, although
there are local exceptions. Short-record constituent estimates are not a full
harmonic calibration or proof that either model or radar is the true amplitude.

## Finer radar does not rescue the existing current field

The separately declared, coordinate-verified 500 m cohort retains its own grid,
finite mask, nominal upper-0.3 m observation depth and original 336-hour window.
All 51,385 near-Gate pairs are Bay-owned; the old coastal mask would omit them.
This cohort is additional evidence, not a replacement for the original 2 km data.

| 500 m near-Gate subset | Pairs | Observed cells | Raw 2 m RMSE | Corrected 2 m RMSE | Zero RMSE |
|---|---:|---:|---:|---:|---:|
| All | 51,385 | 177 | 0.549748 | 0.552187 | 0.449222 |
| Inside Gate | 51,016 | 173 | 0.544940 | 0.547413 | 0.449678 |
| Outside Gate | 369 | 4 | 1.014847 | 1.015251 | 0.380976 |

Units are m/s. Sparse outside-Gate support is explicit. Every original block,
region, depth-mean diagnostic and exact 24-hour repeat comparison remains in the
published results, including harms. On the 48,042 inside-Gate repeat-common pairs,
raw 2 m/corrected 2 m/zero/repeat RMSE are 0.532128/0.534574/0.443663/0.322097 m/s.

Official time bounds are centered ±1,800 s. On the same stricter 45,922
inside-Gate pairs, using the centered mean of the piecewise-linear model improves
raw RMSE from 0.520649 to 0.504576 and corrected from 0.522701 to 0.506525 m/s.
Zero remains 0.440150 m/s. Preceding-hour means are retained and worse here; there
was no lag search. Correct temporal support matters but is not a sufficient fix.

## Native source cells and shallower views are not the missing improvement

Twenty-four hours, indices 0, 14, ..., 322, were declared before new source retrieval.
All original NOAA byte-range responses are retained on compute with hashes,
URLs and valid UTC timestamps. Re-extracting each one reproduces all five frozen
coarse u/v/level/view arrays exactly. No source hour was replaced or omitted.

Native fine-face values were sampled at all original locations, without nearest
water extrapolation. No observed pair was lost to missing or dry native faces in
either cohort. The selected raw layers are public so vertical arithmetic can be
reproduced without downloading the full native files.

| Fixed 24-hour inside-Gate cohort | Pairs | Raw coarse 2 m | Native 2 m | Native 1 m | Native top layer | Zero |
|---|---:|---:|---:|---:|---:|---:|
| 2 km radar | 312 | 0.493039 | 0.520726 | 0.524416 | 0.525386 | 0.331022 |
| 500 m radar | 3,654 | 0.542758 | 0.560211 | 0.562777 | 0.563174 | 0.447523 |

These are paired vector RMSE in m/s. Native 2 m minus coarse 2 m RMS differences are
0.069975 and 0.059819 m/s respectively. Native top minus native 2 m RMS differences
are only 0.012651 and 0.010381 m/s. Finer native sampling and the shallower source
view worsen this radar score rather than resolving it. A source top layer can
span metres, so it is not a resolved radar-depth measurement. The 24-hour subset
diagnoses operators; it is not a substitute for the full 14-day comparison.

## Radar limits need an observation operator, not model damping

The companion radar-resolution study retains official historical processing
metadata showing 100 cm/s radial/total speed settings, with 3 km search radius for
the 2 km product and 0.75 km for 500 m. Those settings and spatial averaging limit how
directly the products test fast narrow-channel currents. They do not establish
that the model amplitude is right or identify why an individual vector is absent.

The separately frozen availability diagnostic does not support a simple
missing-fast-hours explanation. At the thirteen inside-Gate 2 km cells with at
least 168 observations, all 533 wet model samples above 1 m/s have observations;
3,833/3,835 slower samples do. At 159 eligible 500 m cells, observation availability
is 92.670% above 1 m/s and 92.679% at or below 1 m/s. Some 500 m rounded vector magnitudes
slightly exceed 1 m/s (maximum 1.003045), so this report does not assert a strict cap
on every published vector. Radial-level filtering and averaging remain unresolved
without the actual radial observation operator and independent current records.

## Physical bookkeeping still needs repair

The separate [coordinate-contract proposal](basis-followup.md) identifies EN
vectors being used in projected XY displacement, normals and corrections. A
consistent Jacobian/metric contract is required across Bay, coast, wind, waves,
flux and observations. It is deliberately not patched only in native movement.
It cannot explain the raw EN-to-EN radar discrepancy and has no measured
trajectory improvement in this study. Independent in-channel ADCP observations
and actual radar radial geometry are the next strong tests; empirical amplitude
damping is not justified.

The first acquisition wrapper failed before requests because it asked a flow-only
layout for default chemistry variables; its corrected flow-only range succeeded.
The first 500 m comparison attempt failed on read permissions before scoring; the
same immutable files were read without changing permissions on the second run.
The native comparison was repeated only to retain source layers in the public
packet; the scientific metrics are unchanged. All failed attempts remain on compute.
