# Reading the Rječina surveys

Field source for the steady tests is Krvavica, Kožar, Travaš and Ožanić (2017),
[figures 6 and 7 and text on page 57](https://reference-global.com/download/article/10.1515/johh-2016-0039.pdf#page=8),
[DOI](https://doi.org/10.1515/johh-2016-0039). Keep a private copy as
`$SCR/rjecina.pdf`. The checksum is in the script. Render the eighth PDF page
at 1.8 pixels per point. Verify a page size of 1,072 by 1,516 pixels before
reading the hollow circles. The plotted markers are assessments of the field
interface. A triangle identifies a sampling location, including where there
may be no detected interface. The two need separate treatment. No observed
upper bound is inferred from an unpaired triangle. Elevations and chainages
are approximate. Two pixels correspond to about 0.056 m and 7 m. The 8 cm
sensitivity is a reading allowance. The point 0.17 m beyond the bridge by
digitization is assigned to the bridge.

Use `python -B rijeka.py`. The provided pixel vertices describe the bed
and horizontal width at zero elevation. Only the free-surface elevation at
the bridge was read from the *computed* curves, roughly 0.05, 0.11 and
0.17 m. No measured surface record was recovered. The unknown vertical
banks are taken straight down. This gives a sensitivity comparison, not
a reproduction of the surveyed sections or the authors' unsteady code.

Start at the last bridge with upper-layer internal Froude number one.
Set reduced gravity to 9.81 × 25/1,000 m/s². Approximate the surface as
fixed as the subcritical freshwater layer deepens inland. The lower
layer is stationary. Recover the deeper root of upper specific energy
h + U²/(2g′) at each location. Increment that energy inland by
Cd U²/g′ × (1/h + 1/(H − h)) per metre plus optional upper wall loss.
Here h is the upper thickness and H the total depth. An energy below
the next critical value stops this construction. A layer reaching
the bed ends the two-layer solution. Neither is an observed salt toe.
The last supported distance can be limited by the upstream end of the
domain. The diagnostic 0.001 coefficient and factor-of-four bounds are
assumptions. They are independent of the fitted values in the paper.

For comparison, [Krvavica and Ružić (2020)](https://airi.uniri.hr/wp-content/uploads/2020/03/1-s2.0-S0272771419308972-main.pdf#page=9)
show computed sea-level scenarios on the Neretva. The inspected copy has SHA-256
28c8fd4665a25c0ed5d93eadb035077f5cc1f688caafd5ecc39e64845bd527c1.
They do not provide new measured salt fronts for this test.

