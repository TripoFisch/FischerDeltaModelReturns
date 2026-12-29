# Two channels beside Chadbourne Slough

The [California DWR station list](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Library/Modeling-And-Analysis/Files/Modeling-and-Analysis-PDFs/2022-Bay-Delta-Annual-Report.pdf#page=44)
places SNC, SLCBN002, on Chadbourne Slough near Sunrise Duck
Club. The source-channel check puts the station on 476 before
junction 390. Its published and instrumentation coordinates remain
separate. The two paths identified here are on 477.

## Physical evidence

On this [1.4 by 1 km NAIP image](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=580100,4225900,581500,4226900&bboxSR=26910&imageSR=26910&size=1750,1250&format=jpg&f=image)
the west fork and east rejoin appear open. The winding north arm
and straighter south strip go around an elongated island. The
[traces](chadbourne-trace.md) were fixed on that image before
the new terrain was sampled. Positions are approximate. The
two inferred junction locations in EPSG 26910 are (580464,
4226435) and (580950, 4226148) metres.

DWR 477 follows the northern route within 10 m throughout the
interior check, with a 1.30 m median separation. It does not
come within 10 m of the southern one there. The median
separation is 30.05 m. No other nearby axis comes within
20 m on the southern interior. There are four other lines
within 250 m of channel 477.

The [one US survey foot land surface](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer)
has complete support on the two corridors and both interior
tile seams. Median adjacent-pixel changes at the seams are
0.024 and 0.015 m. The following widths use paired land
edges. Each pair gives the two station origins. The counts
give accepted sections over attempts. Nearby crossing arms
can create several separate wet intervals in the same
transverse section. We only used the nearest closed one.

| Surface, m NAVD88 | Northern median, m | Count | Southern median, m | Count |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 17.68 / 17.37 | 45/45 and 44/44 | 8.84 / 8.84 | 41/41 and 40/40 |
| 1.0 | 18.90 / 18.59 | 44/45 and 44/44 | 10.97 / 10.67 | 41/41 and 40/40 |
| 1.5 | 19.81 / 19.96 | 45/45 and 44/44 | 12.19 / 12.50 | 41/41 and 38/40 |

At every level, with the two paths classified separately
between the shared ends, the north arm passes the four-metre
inward bank margin. The south passes two metres but fails four.
These are screens on horizontal clearance, not bed depths.
The aerial lengths are about 689 m north and 631 m south.
The first and last 20 m have common support by design.

## A control east of the split

The [Suisun conservation assessment](https://nerrssciencecollaborative.org/media/files/Vol%20I-II-III_Suisun%20Conservation%20Assessment_Sep2011%28lo-res%29.pdf#page=292)
discusses constrained tidal exchange at six railroad crossings
in western Suisun Marsh. It also documents a past levee failure
at Sunrise Club in 1999. Neither supplies current conveyance
or a measurement of the opening at this particular crossing.
Figure 18 uses aerial widths, not surveyed bridge clearances.

At the visible embankment the +1 m top widths on our three
lines are 27.74, 21.95 and 25.60 m, in order toward the east.
The 21.95 m value is a width on the edited terrain surface.
An unmapped pier, gate or bridge superstructure cannot be
excluded. Do not infer an orifice law, a sill height or a
tidal split from that figure.

## Replication

Run `python -Bu chadbourne_photo.py` using the verified DWR
shapes and public 2022 imagery. Review the registered trace.
Use `python -Bu chadbourne_lidar.py` to retrieve four adjoining
source-resolution tiles. Then use
`python -Bu chadbourne_support.py` offline with the existing
Zone 2 metadata. The analysis uses four-neighbor connections,
separate route masks and local Euclidean erosion with halos
extending beyond the largest requested margin.

This is a candidate parallel arm. The existing cross sections
may already include its water. Any further split must conserve
the original area, storage and transported mass, and keep
the two alternatives clear of the gauge position.
