# Does an aerial photograph show water along the missing channel 442?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-island-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The missing portion of channel 442 follows a continuous waterway along Chipps Island.

## Question

Is channel 442 a real water route between its two projected Bay contacts, or a line over marsh vegetation?

## Method

The original endpoint rule removes a continuous 2.96–3.06 km stretch along this mapped branch. Use a bounded query to the [California Department of Fish and Wildlife 2022 NAIP image service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer) for flight source names and a four-band image. Limit the image to 16 MB and catalogue to 256 KB. Use a 4.8 km square around the midpoint of the two legacy transition locations rounded to the nearest 100 m, UTM 10N easting 596300 and northing 4213300, 3 m centers. Keep the originals and overlays private. Use the catalogued dates, datum, pixel scale, agency and attribution.

Compare the DWR line and compiled route against the coarsened mesh and original mesh with mapped water. Inspect the raw RGB and overlay at the entire branch, especially bends and both openings. Use the normalized green minus near-infrared index at thresholds −0.1, 0 and 0.1 with reference pixels in agreement in both water maps. Separate a 15 m boundary exclusion. At 3 m sample intervals compare each missing centerline, the original DWR alignment, and both adjacent Bay approaches. Test direct pixels and a ±6 m corridor separately. Report the longest consecutive weak stretches. Check image connectivity between approach areas, including a gap-closing sensitivity of 3 m and 6 m. Do not treat a route around the island as support, restrict to a 60 m corridor about the channel.

## Measured

For classifying open water along the sampled centerline, require at least 15 percentage points of separation between wet and dry references at zero, both reference classes present with at least 500 pixels each, and a majority of open-water-like pixels across the three thresholds. For continuity require a raw connected water path at zero between the two approach points within the corridor. Retain any weaker support explicitly. This can support a routing experiment, never a depth or flow correction by itself.

## Results

A USDA 2022 aerial shows the passage at Spoonbill Slough. The DWR source and compiled centerline match the winding waterway to both mouths.

All 973 native line samples and 1,018 original gap samples pass the water screen at zero. A connected path remains in the 60 m corridor before closing any image gaps.

The open reference class passed at 99.7% and the dry reference at 32.1% beyond the edge buffer. The published tile names include three dates.

## Physics

The spatial agreement is strong enough to test route ownership. Mixed pixels and historical tidal stage still preclude depth or flow inference.

## Prediction

No current measurement or forecast score measured.

## Decision

Carry this route into a reciprocal transport experiment. Retain the image privately and label it as historical.

## Limitations

The orthophoto is a particular historical surface. Vegetation, shadows, tide and mixed pixels can break a visible path without blocking water. No sonar, velocity, depth or exchange observations can be inferred from color alone.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry this route into a reciprocal transport experiment. Retain the image privately and label it as historical.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-island-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-island-20261229.json)
