# Evidence and limits of the planform test

The earlier [source inventory](../bay_survey_aerial_20261229/methods.md) covers imagery years, date uncertainty and the USGS records. The original 2020 and 2022 cutouts represent summer surface water. The earlier measurements cover 2017–24. No new agency data were collected. The numerical methods and scoring rules are in [the design](design.md).

## Path validity and image transfer

The complete river windows contain 623 sampled labels, of which 487 belong to the scoring region. Six independently fitted paths correspond to seven station neighborhoods because the Newman windows overlap. The two smaller tributaries without explicit axes remain unsupported. Every alternative uses the same labels, endpoints and images. The synthetic tests cover crossed, collinear and touching segments, a straight offset, an observation gap and competing threads.

Two intuitive methods were excluded by the geometric safeguards. The nearest-water alternative lengthened the Bear segment by 40.1% and the midpoint method by 52.6%. The midpoint method also lengthened the Yuba by 28.6%, the San Joaquin by 43.5%, the Tuolumne by 26.1% and Yolo by 24.1%. Smoothing the midpoints passed the geometric tests. Of the remaining paths, 2020 favored the global search with a reward for interior water distance. That path had a mean displacement of 10.82 m across rivers and a maximum of 60 m. Window length changes ranged from −0.034% at the Bear to +4.51% at the San Joaquin.

| Fitted alternative | 2022 within 5 m | Within 15 m | Within 30 m | Geometry |
| --- | ---: | ---: | ---: | --- |
| Original | 67.34% | 81.44% | 90.00% | Reference |
| Nearest local pixel | 76.85% | 91.32% | 95.15% | Failed |
| Nearest local chord midpoint | 84.47% | 92.49% | 96.61% | Failed |
| Smoothed midpoint | 81.34% | 91.72% | 96.49% | Passed |
| Global path with continuity | 76.58% | 92.61% | 97.25% | Passed |
| Global path favoring channel interior | 91.02% | 95.85% | 98.77% | Passed |
| Global path combining three masks | 90.81% | 96.08% | 99.11% | Passed |

The table shows the primary threshold with equal weight per river. The combined-mask option did slightly better at 15 and 30 m in the later year. The earlier choice remained fixed. For the selected path the mean of the river 90th percentile distances fell from 20.37 m to 5.99 m. Leaving out one river at a time gave a 15 m improvement between 8.71 and 17.73 percentage points. Both original and selected paths reached the 30 m ceiling under the permissive threshold. This prevented a full pass.

## Station placement

Keep a marker, its registered station and the survey offsets separate. Compare the same 366 field rows at six supported positions in both images. At 15 m, the mean of the six station percentages changes from 80.67% to 95.14% in 2020 and 64.50% to 87.50% in 2022 after projecting the marker to the nearest point of its own river. Removing rows using extrapolation leaves 302 rows and still improves the average in both years. At Newman above the Merced, however, support drops from 51 to 44 out of 52 rows in 2020. The projection fails the no-large-local-loss rule. Requiring 100 m of along-river change with less than 100 m transverse miss does not remove this failure.

Six direct station references retain a direction and minimum displacement above 100 m through the 100 m marker perturbation ring. They are Sacramento sites 11377100, 11389500 and 11447650, lower American 11446500, Bear 11424000 and lower Stanislaus 11303000. These are coordinates requiring confirmation. Vernalis has its registered distance beyond the drawn San Joaquin end. Nearest projection there clips at the outlet and cannot provide an independent relocation.

## Local timing sensitivity

Changing only the six stable references would imply a local shift over one 15-minute interval at 117 of 384 eligible 2023–24 direct-site observations using observed discharge divided by area. Earlier fitted velocity gives 123, kinematic wave speed 79 and downstream gravity-wave speed zero. The samples span 21 sites and include unchanged locations. Median local advective shifts at Wheatland are +64 and +115 minutes in 2023 and 2024. At Ripon they are −60 and −99 minutes. A positive sign here measures increased river distance from an upstream reference. For a release point moved downstream, the remaining distance to the mouth gets shorter. These sensitivities are not measured timing errors.

## Field widths and hydraulic geometry

A strict seven-day match between field date and all possible image dates gives only two resolved original positions in 2020 and one in 2022. Even 31 days gives only two and three, with two and six from the projected origin. Low support, variable discharge, clipping and possible intersection with adjacent threads prevent confirmation of a hydraulic width. The three chord measures are reported in the order nearest wet thread, combined wet lengths and full outer span, followed by the earlier geometry law at measured discharge.

The field comparison uses area, width and depth in that order. It contains 221 sections at 26 stations in 2023 and 286 at 30 in 2024. The control fits the existing channel law on positive, single-channel earlier surveys. Later discharge is supplied to all methods. Only downstream Newman and Yuba qualify for a location tendency at the original origin. Wheatland also qualifies when the projected origin is used. At all other stations the control is retained. The later actual field position is unavailable to a prospective estimator and appears only as a diagnostic.

At the projected origin the 0.4 area response changed network area log error from 0.3030 to 0.3054 in 2023 and 0.3651 to 0.3658 in 2024. Network width error rose from 0.2255 to 0.2273 and 0.2352 to 0.2376. Holding area fixed improved 2023 depth but slightly worsened 2024 depth. At Wheatland both years' width errors rose, from 0.3549 to 0.3901 and from 0.6405 to 0.6686. The sparse active support and concentration of adverse cases rule out a physical correction. Keep the later-survey sensitivity, matched station resampling and all failed outcomes available for inspection.
