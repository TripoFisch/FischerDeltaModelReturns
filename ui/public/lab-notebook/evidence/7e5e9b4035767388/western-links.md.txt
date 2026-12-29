# What the western slough banks actually show

Start with the [position check](western-contrast.md). The six mapped
channels between the two gauges share a loop. The loop contains six
distinct model nodes. This corrects a count of seven in the frozen
plan. Both ends of each of the six reaches were checked.

## Independent imagery and uncertainty

- [Fork 391](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=6530680,1822182,6532880,1824382&bboxSR=6418&imageSR=6418&size=960,960&format=jpg&f=image)
  has an apparent Y connection with high banks separating the three
  branches from adjacent ponds. [Fork 382](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=6531404,1818370,6533604,1820570&bboxSR=6418&imageSR=6418&size=960,960&format=jpg&f=image)
  also has a junction with several small bank structures and apparent
  docks beside a building. The image does not establish gate operation
  there. The path going north and then east corresponds to channel 480.
- [Channel 476](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=6532287,1828486,6534287,1830486&bboxSR=6418&imageSR=6418&size=800,800&format=jpg&f=image)
  makes a nearly square turn between embankments. The smaller
  straight waterway next to the lower bank is visibly separate at
  this scale. The main channel remains visibly open through the corner.
- [Channel 479 near the second narrow section](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=6532692,1824737,6534692,1826737&bboxSR=6418&imageSR=6418&size=800,800&format=jpg&f=image)
  appears to have a small branching arm near its turn. Its visible
  extent does not establish through-flow. The [other 479 check](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=6535633,1825282,6537633,1827282&bboxSR=6418&imageSR=6418&size=800,800&format=jpg&f=image)
  at a failed uncensored transect shows a paired bend returning almost
  on itself around an interior work area. A long transect here can
  cross the channel twice. This supports caution about a single-axis
  representation and the assumed orientation of the banks.

## Replication

The [source elevation method](terrain-guide.md) uses NAVD88 and
NAD83(2011) California State Plane Zone 2, EPSG 6418. For the larger
survey, request nominal 3 US survey foot spacing, 0.9144 m rounded,
from the 1-foot source by nearest-neighbor sampling. Multiple adjacent
windows with the same orientation, extent convention, datum, pixel
size and cloud service are read at their original retrieved pixels.
No protected simulation-year archive is used.

Use the shared [study environment](recheck-guide.md). Run
`western_tiles.py` in public retrieval scratch. Then run offline.

```sh
python -Bu western_xsections.py
for k in 481 479 469 476 474 480
do
    python -Bu western_corridor.py "$k"
done
python -Bu western_corridor.py collect
python -Bu western_limits.py
```

Return to isolated retrieval for `western_detail.py`. It checks the
two connected-component limits and the first unsupported +1.5 m
section in the shifted 479 series. Then run `western_check.py`
offline. All public image URLs, tile extents, content sizes and hashes
are in the result files.

A corridor uses distance to the entire line. Where a centerline
makes a tight hairpin, a sufficiently broad corridor can pass an
area the original line does not follow. Require endpoint access before
and after eroding lateral margins, interpreted with the photographs.
An erosion test approximates clearance and is not inverse hydraulics.

Analyze the width normal to the local axis over a 35 m tangent
interval. Use 281 nearest-neighbor samples at one-metre increments.
Only count a span when flanked on both sides by at least three
finite above-stage samples. At bends choose the near span by the
registered distance rule. Keep both sampling origins and all three
levels. For width comparisons use hydraulic cross sections at their
actual computational distances, linearly interpolating the section
and midpoint top widths. Compare the **median of paired ratios**.
An auxiliary measure of accommodation between +1 and +1.5 m is
half the sum of the two widths times the half-metre height difference.

The four reaches near Cygnus have median lowest sampled surfaces
of about +0.10 m, as expected where water is hydroflattened.
Channels 476 and 479 commonly have around +0.74 m instead.
The survey cannot distinguish true level, time of acquisition,
the effect of vegetation or a processing seam at these sites.
Failure of a low path at +0.5 m there cannot establish a dry channel.
Never derive an invert from this image.
