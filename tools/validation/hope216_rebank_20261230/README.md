# How much of the New Hope flood error can geometry fix?

**For the 6 April 1986 image, moving the same amount of visible water
cannot fix most of the error in a projection based on the previous
week's losses.** That projection marked 21,903 wet samples. The
satellite water flag marked 17,280. At least 4,623 of the 4,837
mistakes would remain even if an oracle could put every wet sample
in the best possible location. That is 95.6%.

A second calculation using a **fixed illustrative loss** had a much
smaller mismatch in total wet count. It made 951 mistakes on the same
day, only 87 of which are unavoidable under the same test. On that
trajectory location matters a great deal.

We changed neither trajectory. The question concerns the [earlier New
Hope reconstruction](../hope216_geometry_20261230/README.md) of a
breach and flood on a leveed tract. All these dates were previously
opened for development. This is a diagnostic reconstruction using
observations. There is no forecast or competition score here.

## What the two calculations assume

The earlier work estimated each starting level from prior Landsat
images. It used alternating groups of spatial cells, scoring each
later view in the other half, then reversing the roles. We
[reconstructed](baseline.json) all 12 hydraulic cases and the earlier
scores. Every result uses the same earlier level, net withdrawal,
supply limit and remaining volume as that calculation.

* **Previous loss** carries forward the net loss inferred from the
  two preceding water levels and the elevation survey. For 6 April
  the earlier pairs gave about 0.13 and 2.42 cubic metres per second.
  For 22 April they gave about 8.85 and 8.50.
* **Fixed loss** uses the earlier constant comparison of 300 cubic
  feet per second, about 8.495 cubic metres per second. It is a
  previously published scalar scenario. We read no observations at
  the analogue site. There is no record here that New Hope used
  that pump capacity or ran such a pump during the flood.

We cap drainage at available water. The archive calls these cases
`volume` and `jones`. The observation calculation never returns or
withdraws water. It projects the same remaining storage into a camera
view. Each row scores the common clear target area that was dry in
both earlier autumn images. Repeated cells and rates are dependent.

## How the camera comparison changed

We used the same 30 m observation grid, dates and underlying terrain.
A wet sample covers more than half a camera pixel. False wet counts
dry samples marked wet. Missed wet counts wet samples marked dry.

| Proxy | Day | Clear samples | Earlier nine-point errors | Exact overlap errors | False wet | Missed wet |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fixed | 6 April | 33,765 | 959 | 951 | 519 | 432 |
| Fixed | 22 April | 38,353 | 1,350 | 1,349 | 684 | 665 |
| Previous loss | 6 April | 33,765 | 4,849 | 4,837 | 4,730 | 107 |
| Previous loss | 22 April | 38,353 | 1,665 | 1,651 | 614 | 1,037 |
| Either | 8 May | 38,358 | 32 | 32 | 0 | 32 |

The [overlap calculation](projection.json) reduced total and squared
errors in all four April rows compared to nine-point sampling. No
error component increased there. Against the earlier symmetric camera
test the picture was mixed. On the first April view with fixed loss,
the alternative water flag reversed an eight-sample improvement to a
two-sample loss on common support. **We kept every operational
setting and stored benchmark unchanged.** The new operator is useful
for independently checking how much of a pixel is geometrically wet.

### What failed before the exact calculation

* [Moving each earlier wet patch inward](distance.json) conserved
  its projected area but damaged the result. The first fixed-loss view
  went from 959 to 4,366 errors and the next from 1,350 to 6,274.
  Moving water toward the old edge did worse. The [ranking method](retreat_area.py)
  treats each four-connected earlier patch separately, distributes
  tied positions evenly and never borrows from other patches. This is
  a separate implementation of the position hypothesis. It uses no
  other location's observations or results. It preserves an equivalent
  volume under equal mean depth, but can mark ground above the modeled
  water level. That is a physically unsupported change.
* [Restricting movement](shore.json) to neighboring cells already
  partially wet prevented movement into fully dry cells. It did not
  consistently help. Prioritizing the larger mapped fraction raised
  fixed-loss mistakes to 984 and 1,354. Even the best possible
  camera placement cannot repair missing or excessive supplied water.
* [Registering the camera](registration.json) to the last observed
  edge was inconsistent. Both spatial halves first favored a 15 m
  west shift on 14 March, then north on 21 March. The April fixed-loss
  counts increased to 991 and 1,375 when carrying the last shift.
* A fine cell is assigned to the active bed or connected margin when
  storage is computed. The previous observation operator then checks
  coarse membership again at each camera subsample. [Using just the
  first assignment](owner.json) recovered some visible water but
  changed only one to four central wet decisions per April realization.
  This difference concerns the observation rule and is separate from
  the hydraulic ledger.

### How we tested the new geometry

The [portable operator](pixel_overlaps.py) accepts an explicit projected
mesh, mask, camera spacing and extent. It validates the exterior and
every local turn, then clips each active quadrilateral against the
intersecting camera squares. For a unit pixel it integrates the
horizontal coordinate clipped between zero and one against vertical
displacement along the part of each edge between heights zero and one.
The absolute line integral gives the overlap area. The sparse matrix
is independent of water level and supports many hydraulic states.

The [site adapter](area_receipt.py) projects the four corners of
each fine angular cell into UTM zone 10N. Straight segments between
those corners approximate the projected edges. We used 348,680
source cells with 620,861 nonzero overlaps on 133,200 camera pixels.
The largest discrepancy in summed projected wet area on the historical
cases was below 0.000000004 square metres. The area check includes
the entire camera image before any score mask. The earlier comparison
footprint omits up to about 9,831 square metres of that projection
by design. It cannot be used as a volume ledger.

The camera projection and the solver's fixed planar cell area are
different metrics. Their wet area totals differed by as much as about
94,762 square metres. No volume was rescaled. Independent polygon
clipping agreed within 2.3 times ten to the minus sixteen of a pixel
over 80 synthetic rotated or sheared tests. We also tested analytic
squares, a diamond, translated and subdivided grids, empty inputs,
overlap and edge truncation.

The [symmetric tests](combined.json) use the same geometric operator
on a 7.5 m subgrid. A half weight on the exact projection plus one
eighth on each of four 15 m displacements gave 940 and 1,329 mistakes
on the fixed-loss April views. With the prior-loss projection those
counts were 4,843 and 1,645. The first was worse than both exact
overlap alone and the earlier symmetric view. The two-axis alternative
did better on the fixed case but lost more on 6 April with prior loss.
The smaller displacement did not pass either. These are scenarios for
camera alignment. No measured response function was imposed.

## What we know about measurement uncertainty

[Alternative observations](labels.json) include two satellite-supplied
water flags on each April day and a third green versus shortwave
infrared comparison on 6 April only. We kept both simple and buffered
clear masks. On disagreements we allowed either binary assignment
separately at every pixel. We summed the best and worst change for
each disputed sample and retained the change on agreement samples.
Only five of twelve paired comparisons guaranteed a positive binary
gain for exact area over nine samples. A common error in both flags
is outside those bounds. May had no alternate labels here.

The [error bounds](limits.json) use three different constraints.
Keeping the same number of wet decisions leaves at least the absolute
difference between predicted and observed wet counts. Keeping instead
the same set of predicted fractions, the best possible squared error
comes from putting the largest fractions on the wet observations.
Finally, keeping only the total fraction gives an even more optimistic
bound by spreading the surplus equally across dry samples, or a
shortfall across wet ones. These are mathematical limits that use the
target labels. They never feed predictions. All 36 small tests
agreed with enumeration and constrained optimization.

For the prior-loss projection on 6 April the smaller common two-label
area has 31,690 samples. Even treating every disagreement as water
leaves 4,331 excess wet decisions. On 22 April the sign reverses.
Even the driest assignment leaves a deficit of 81. The next
inference cannot be based on the sign of one prior error alone.

## What would be needed to explain the rate

The [net loss test](loss.json) asks what **constant net loss** would
match the range of counts implied by sensor disagreement. We order
the contributing fine-cell spill elevations in each camera pixel.
When the sum of the associated area weights first exceeds half, we
get the level required for that pixel to register wet. The stored
volume at this level, the earlier volume and the interval give the
rate that would dry that pixel. The lower bound on rate is included,
the upper excluded. The inverse check reproduced the original
binary classifications for both proxies at every target.

| April target | Pooled two-label rate range | Range satisfying both halves separately |
| --- | ---: | ---: |
| 6 April | 8.52 to 9.06 m³/s | 8.77 to 8.92 m³/s |
| 22 April | 8.47 to 8.66 m³/s | 8.56 to 8.57 m³/s |

The pooled intervals overlap. The more demanding intervals in the
last column do not overlap across those dates. Adding the third
indicator widens the pooled 6 April interval to 7.33 to 9.08 m³/s.
These ranges describe combinations compatible with visible counts
under the assumed terrain and starting levels. They are neither
confidence intervals nor observations of actual pumping. The May view
has only one label and near-complete drainage. It cannot establish
a precise rate after the tract emptied.

[Changing the starting level](uncertainty.json) alone would require a
reduction of about 56 cm and 36 cm on the two halves for the prior-loss
proxy on 6 April. Even the third indicator leaves about 47 cm and
28 cm. Differential shifts of 10 cm cannot explain that discrepancy.
The next view needs only about 2.1 cm in one direction and 0.4 cm
in the other. A common 10 cm vertical shift in both terrain and level
cancels. The sensitivities are stress checks, not claimed station
uncertainties.

The most useful missing observations are simultaneous field water
levels and actual withdrawals during the interval between 21 March
and 6 April. Their timing could separate a change in net drainage
from the assumed stage at the first image. A second flood and a
measured camera response would be needed for wider transfer.

## Sources and exact checks

Use the public source references, coordinate conventions and earlier
archive layout in the [New Hope terrain
guide](../hope216_geometry_20261230/README.md). The underlying
[Landsat event records](../new_hope_events_20261230/imagery.json)
and [dry reference records](../new_hope_events_20261230/baseline.json)
identify the images. The dry checks are 26 September and 6 November
1985. The event dates are 14 and 21 March, 6 and 22 April, and
8 May 1986. The exact [projected input checks](baseline.json)
include source hashes. The [second optical
source](../delta_flood_front_20261230/optics.json) is a separate
interpretation of the April imagery. No later scene or unmeasured
operating decision enters an earlier score.

This work uses the existing terrain survey many years after the flood.
The optical footprint assumes straight edges across small projected
quadrilaterals. The served elevation grid can smooth steep banks and
the recorded land divisions can postdate emergency repairs. Read
surface area, equivalent storage loss and hydraulic discharge as
separate quantities.

For replay set SURVEY_CACHE to the private survey directory from that
guide and EVENT_CACHE to its historical event directory. The sibling
partition and floodfront directories must retain the earlier line and
optical inputs. Use the Linux 2.1.5 research environment, Python 3.13.5,
the matching local project and native libraries, and the pinned versions
in [checks.json](checks.json). Keep assertions enabled, the archive
read-only and the network disabled. Run from the repository root.

```sh
D=tools/validation/hope216_rebank_20261230
python -B "$D/verify216.py" "$SURVEY_CACHE" "$EVENT_CACHE"
```

The [offline verifier](verify216.py) recomputes all eleven records
and compares exact bytes. Each calculation runs in a separate process
because the historical loaders retain their original input directories.
The comparison code checks the earlier event and geometry receipts
before and after scoring. Keep the earlier archives unmodified. A
source revision needs a new experiment. The study contains no raw imagery, survey tiles or private input paths.
