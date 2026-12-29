# A measured bend in the Netherlands

## What was measured

The [Delft record](https://repository.tudelft.nl/record/uuid%3A7a35d722-1373-447d-af50-f3aed341c02b)
identifies the laboratory investigation. The numerical readings
here come from the **experimental symbols** in a later publication,
the [2013 conference proceedings, PDF pages 18–20](https://backoffice.biblio.ugent.be/download/4238392/4238452#page=18).
These are graphical reconstructions, not original instrument files.

Figures 1–3 and Table I give a rectangle 1.7 m wide with straight
approaches 6 m long. The bed is level. Flow enters on the right,
circles to the left and exits on the left. The inside and outside
radii 3.4 and 5.1 m put the centerline at 4.25 m and the total
length at 25.35 m. The plotted water levels are elevations in
metres, with 0.189 m³/s prescribed at entry and 0.18 m water
level specified at exit. The bank readings are 0.10 m inside
the corresponding walls, leaving a 1.50 m measured span.
The seven sections are at 0°, 45°, 90°, 135°, 180°, 2 m
after the turn and 4 m after it. All angular positions are
relative to entry. The last section is still 2 m from the outlet.

## Source checks

* [Independent description of the apparatus, 2011, p. 389](https://www.idc-online.com/technical_references/pdfs/civil_engineering/3D%20Open%20Channel.pdf#page=9)
  gives the same center radius and leg lengths and rounds
  discharge to 0.19 m³/s with the same outlet condition.
* [The other reproduction, Fig. 5](https://www.tuflow.com/media/5020/2020-application-of-higher-order-bathymetry-representation-in-fixed-grid-shallow-water-solvers-gao-et-al-iahr-apd-japan.pdf#page=4)
  calls 4.25 m the inside radius. That would give a 5.10 m
  center radius and 28.02 m length. Both conflict with the
  first set of dimensions. Retain this as a geometry sensitivity
  and avoid fitting a radius from pressures.
* [The Mississippi CCHE report, Table 3.3](https://www.ncche.olemiss.edu/sites/default/files/files/docs/cche2d/validation.pdf#page=29)
  also puts 4.25 m on the centerline, but lists a different
  discharge. Another [IAHR paper](https://iahrapd2020.xsrv.jp/proceedings/pdf/1-5-8.pdf#page=2)
  has conflicting hydraulic parameters. Neither contributes
  pressure or velocity values.

## Numerical recovery

For the 2013 proceedings use original image objects on PDF
page 20, printed p. 10, Figs. 5–7. At each section read the
black square (inside and center) or circle (outside). Inspect
the original symbols, reject model curves and invert two
labeled vertical ticks on each image independently. The first
outer symbol is centered on the left axis. It is visibly wider
than the axis, round to both sides, at the 0.204 m tick.
Keep this overlap flagged for sensitivity. Pixel centers and
the three separate ranges are in the readings script.
Allow 6 pixels for a square and 8 pixels for a circle, including
symbol radius, axis placement and rounding. Summing both
bank uncertainties gives about ±0.55 mm on the difference.
This is extraction precision only. Gauge uncertainty is
unknown.

| Section | Position | Outer above inner in mm | Other reproduction in mm |
| --- | --- | ---: | ---: |
| 1 | Start | 6.63 | 5.32 |
| 2 | 45° | 12.62 | 12.53 |
| 3 | 90° | 13.80 | 13.22 |
| 4 | 135° | 13.30 | 13.05 |
| 5 | End | 7.29 | 6.70 |
| 6 | 2 m after | 0.16 | unavailable |
| 7 | 4 m after | 0.18 | unavailable |

The second plot is a weaker check. Its abscissa counts in
reverse, and the station mapping is inferred from the 6 m
approach and approximately twelve numbered intervals through
the turn. Use orange and gray experimental centers at section
numbers 6, 9, 12, 15 and 18. The two series overlap farther
downstream. The estimated reading interval of ±2.06 mm
excludes uncertainty in that longitudinal correspondence.
No second-paper observations enter model scoring.

## Reproduction

Run `python -Bu delft_files.py` with internet access, then
`python -Bu delft_images.py` and `python -Bu delft_readings.py`
offline in this directory. Check the two PDF hashes against
the stored receipts, and use pypdf with Pillow, NumPy and
SciPy. `$MC/curved` is private staging for laboratory files.
The marker coordinates are a human reading of image pixels.
The scripts require the expected ink and color at each point
and preserve the axis-overlap flag. Only numerical readings,
checks and provenance belong in the public notebook.
