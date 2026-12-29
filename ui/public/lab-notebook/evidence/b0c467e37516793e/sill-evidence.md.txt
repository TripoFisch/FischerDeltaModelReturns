# Raised entrance in a Dutch movable-bed model

**T. V. de Ruijsscher and coauthors, 2019.** The
[paper in Advances in Water Resources 134, 103452](https://doi.org/10.1016/j.advwatres.2019.103452)
corresponds to [chapter 3 of the Wageningen thesis](https://edepot.wur.nl/503236#page=63).
The authors made their
[replication material](https://doi.org/10.4121/uuid:28c4754b-d749-4060-b73d-1e971558bf00)
available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
I extracted the flow ratios from the authors' figure. The original
velocimeter files were outside this review. I changed units
and expressed the ratios as percentages for reading. The authors
have not reviewed these calculations.

## What the experiment can answer

The work tested the intake of a longitudinal training dam at
geometric scale 1:60 in the Kraijenhoff van de Leur Laboratory,
Wageningen University & Research. The open flume is 12.8 m long
and 2.6 m across, horizontal, with recirculation and an inlet flow
straightener. It contained a 0.20 m bed of mobile granules.
The median grain diameter was 2.1 mm and the 90th percentile
2.9 mm. The sediment density was about 1,055 kg/m³. The scale model
therefore cannot be rescaled to the Sacramento River simply by
multiplying the dimensions and discharge.

The dam follows the flow. Above its nose the gravel sill runs
about 3.95 m along the stream. The published geometry series starts
at 25 mm above the initial bed in A, rises from 25 to 75 mm in B,
falls from 75 to 25 mm in C, and stays at 75 mm in D. The reported
side slope is 1 vertical to 2.5 horizontal. Each letter first saw
low water (1), followed directly by high water (2). Each phase
reached dynamic dune equilibrium before observation. The authors
describe the dam as emerged in 1 and submerged in 2. These are
eight conditions on four related beds. No reset was reported
between the two conditions on one bed.

The typical approach values from thesis Table 3.1 are specific to
the reach between 2 and 4 m in B1 and B2. They were 20.4 and
35.5 L/s with depths 96.8 and 146 mm respectively. The authors
report a 92 mm dam, yet the data-processing reference in RF1 uses
a 100 mm crest above the initial bed. The crest submerged under a
uniform 96.8 mm depth would contradict the low-water description
if the first height were used directly. Upstream water depth and
local water height relative to the initial bed need not coincide
in a movable-bed flume. Use the observed regime and check both
vertical choices. Do not treat these numbers as simultaneous
measurements at the dam and at the outlet.

## What was measured

An electromagnetic meter supplied the total flow check. The authors
estimated discharge in each arm from cross-channel profiles measured
at x = 12 m. Thesis equation 3.7 integrates acoustic measurements
over part of the depth and extends the velocity profile below and
above that range. RF1's discharge loop selects these downstream
profiles in both flow regimes. It uses additional transects in the
high regime as a check. The figures display the ratio of the
estimated side flow to the sum of the two estimated outlet flows.
Neither outlet was independently gauged by a full-depth flow meter.

The authors' plotted bounds derive from discrepancies with the
total meter across transects. They are asymmetric. They express
closure under the authors' method and have no stated probabilistic
coverage. For example, a common error affecting both channels can
alter the discrepancy with the total without equally affecting
the split. Conversely, errors of opposite sign can cancel in
the total. Preserve these bounds alongside the actual deviations.

RF1 uses a second coordinate convention for profile selection.
Its threshold at a carriage coordinate of 1,600 mm separates
the two channels. In the published plan (thesis Fig. 3.4) the side
bank is at y = 0 and the sill traverse is at y = 888 mm. The
reduction routine cross_section_LTD.m samples a cross-line
at 890 mm on a 5 mm grid. The dry-bed reference area is based
on x = 4,000–7,950 mm and 100 mm crest-to-bed height. Thus
area ratio on the horizontal axis is a geometric descriptor
reduced from separate laser measurements. It is neither an
instantaneous wet opening nor a side-water fraction.

## Recovered numerical observations

The [numeric extraction](sill-observations.json) pairs the eight
filled dots of the RF4 vector discharge figure with the vertical
bars in the order of the RF1 loop and printed labels.
Horizontal and vertical plotting box limits, first and last ticks,
point alignment with bars and containment were checked. The
precision of the saved coordinates reflects file geometry. It is
not the experimental accuracy.

| Bed and flow | Relative area | Side share (%) | Plotted span (%) |
|---|---:|---:|---:|
| A1 | 0.620 | 24.03 | 17.56–32.89 |
| A2 | 0.621 | 28.91 | 21.43–38.98 |
| B1 | 0.459 | 11.06 | 8.53–14.33 |
| B2 | 0.474 | 29.16 | 25.42–33.44 |
| C1 | 0.455 | 12.92 | 8.90–18.73 |
| C2 | 0.462 | 29.35 | 24.36–35.36 |
| D1 | 0.319 | 2.40 | 1.93–2.97 |
| D2 | 0.307 | 31.22 | 26.38–36.94 |

The two tilted sills gave overlapping ranges. Their modest observed
difference is weak evidence for which direction of tilt matters more.
The large fall from A1 to D1 and its disappearance after crest
submergence are much more informative. Both bed motion and flow over
the crest may contribute to the change.

## Reproducibility and limits

Use the [source inventory](dutch-catalogue.json), then run
`sill_files.py` and `sill_files.py figures` to retrieve the
selected small supplements. These scripts check byte counts and
publisher checksums, preserve SHA-256 and inspect only selected
members. No downloaded code is executed. Check the RF0 index,
RF1 figure and reduction scripts, RF4 geometry and velocity
figures, and RF5 README. Run `sill_observations.py` to read the
plotted intervals. The [small-file receipts](sill-receipts.json)
and [RF4 receipt](sill-figures.json) are recorded.

Multi-gigabyte raw captures were excluded. Neither per-arm tail stage,
bed relief at the outlet nor a fresh reduction of the acoustic data
was available in this subset. The raw velocity conversion also calls
for specialist software. No duplicated pseudo-observations, startup
transients or extra AB cases were added. The data support a reduced
diagnostic of pressure and flow partition and their sensitivity to
overtopping. They cannot establish a unique friction or sill coefficient
for a full flume replay or a tidal river.
