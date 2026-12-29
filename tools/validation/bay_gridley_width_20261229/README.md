# Can the river itself confirm the Gridley water level?

The downstream gauge was about 0.29 m higher than expected from upstream releases during part of June 2026. We checked whether more water was visible in satellite images near the gauge.

**The pictures do not settle the question.** On June 22 and 27 the upstream reported releases were within 1%. The later overpass would have been particularly useful because the measured water level dropped between them. Clouds obscured 82% of our river corridor on June 27. The other usable 2026 comparisons had substantially different releases.

| Overpass in 2026 | Reported stage (m) | Reported discharge (m³/s) | Earlier release (m³/s) | Mapped water in the corridor (m²) |
| --- | ---: | ---: | ---: | ---: |
| June 12 | 22.92 | 163.70 | 114.23 | 128,239 |
| June 17 | 23.01 | 180.12 | 127.26 | 135,524 |
| June 22 | 23.11 | 198.47 | 142.24 | 129,200 |
| June 27 | 22.79 | 140.85 | 141.58 | Unusable |

Stage is reported height on the station scale. Downstream discharge is computed from that gauge. Earlier release is the reported Thermalito total three hours before the nearest whole hour. Mapped water uses the original green-minus-near-infrared test with valid area adjustment, rounded to square metres for traceability. The underlying grid is 10 m. Pixel counts cannot measure volume or establish the level to centimetres.

## What did work?

One alternative estimated partial water coverage at mixed bank pixels using the scene's own water and land colors. On eight earlier 2024 dates the near-infrared version reduced leave-one-date-out stage error from 0.279 to 0.262 m. That remaining error is close to the size of the disputed water-level difference. The wide downstream lobe and the narrower reach at the gauge also behaved differently. No method justified correcting a measured water level.

The [registration and gates](rules.md), [maps and interpretation](methods.md), [candidate overpasses](chosen.json) and [reproduction guide](reproduce.md) explain how the 18 new crops were chosen and how the dates line up with the river record. See [the original stage discrepancy](../bay_feather_ledger_20261229/README.md) for the earlier evidence.

Contains modified Copernicus Sentinel data 2022, 2024 and 2026. [Source distribution](https://registry.opendata.aws/sentinel-2-l2a-cogs/) and [Copernicus use terms](https://dataspace.copernicus.eu/terms-and-conditions).
