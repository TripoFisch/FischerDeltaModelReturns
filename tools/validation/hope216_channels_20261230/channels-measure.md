# Can a wider water map win just by covering more ground?

Registered 2026-12-30T17:08:34.460701+00:00 on the 2.1.5 research tree.

Will a candidate still look better when both false wet and missed wet errors are normalized by their actual opportunities?

Use the native 10 m Sentinel-2 B03 and B08 contrast as primary water indicator. Compare B03 against the matching 20 m B11 value, and the delivered 20 m SCL water category as distinct optical checks. Keep only SCL vegetation, bare ground and water codes, valid measured reflectance from zero to one, positive denominators and at least 65 percent local support across the full 10 m footprint. Report the delivered coarse class as a 20 m label, even when repeated. Also require agreement between all three tests away from a one-cell cloud margin for a conservative sensitivity.

On common support, report the count of clear pixels, wet observations, false wet, missed wet, precision, false wet divided by observed dry, misses divided by actual water, intersection over union and balanced accuracy. Undefined denominators stay missing. Compare supported observations by date and score pooled totals without averaging ratios over sparse observations. Repeat at the footprint of a 30 m sensor using a strict visible majority and complete nine-cell support, preserving geographic alignment.

Separate scores on the named bypass component from a corridor extending 100 m either side of the canal, its downstream portion and the first 100 m downstream. Also keep the original full image as a diagnostic. Include all selected dates meeting optical support without selecting by disagreement. No one bad gauge or cloudy date may be silently deleted.

Require budget closure for all four confusion counts at fine and coarse scales and synthetic tests of zero, full and mixed pixels, common support and translational alignment. Report disagreement between optical labels before claiming a direction. Keep new labels completely out of model fitting.

Missing water under vegetation is possible. A conservative agreement label selectively removes mixed pixels and cannot establish absence of water. A coarse reconstruction combines 10 m samples and is not a new Landsat image.
