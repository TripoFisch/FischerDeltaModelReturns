# Are Alviso’s out-of-mesh sensors physically on water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-aerial-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

Both slough locations appear at water boundaries in the 2022 aerial views. The feeder sits beside a narrow and curved arm.

## Question

Can contemporary aerial imagery distinguish an omitted channel from a thermometer projected onto dry land?

## Method

The geometry study found the two slough coordinates outside the connected mesh by 50 m and 685 m respectively. Inspect two [USDA 2022 NAIP](https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed) windows centered on the official locations. Keep 3.6 km squares projected to UTM 10 at 3 m per pixel. Four bands including near infrared, with the source products at 60 cm. Keep tile names, possible flight dates, dimensions, raw hashes and exact query strings. Restrict retrieval to two private images at most 8 MB each and two public tile indexes at most 256 kB each.

Independently inspect the original-color photographs and map overlays. Keep the same green and near-infrared water index at both sites. Report water-like fractions within 15, 45 and 150 m using thresholds 0 and ±0.08 with green above 30 and near infrared below 120 on the underlying 8-bit scale. Compare the mapped shoreline. Flag dark, reflective or ambiguous material and any possible bridge, gate or berm. Do not identify water from colour alone.

## Measured

A large out-of-mesh distance can justify inspecting a missing waterway only where imagery, published station description and/or mapped bank agree. Report disagreement explicitly. Keep this imagery as a later spatial check with no direct effect on the thermal forecasts.

## Results

The two USDA NAIP scenes cover 3.6 km squares at 3 m sampling. Both source indexes include possible flights on 19 May and 8 September 2022.

Within 15 m of the main slough station, 59% of image pixels passed the central water screen and 43% were mapped water. At the feeder the corresponding shares were 86% and 71%.

The feeder panel shows the slough turning beside the developed bank and a dike between broad open water and the station. Some buildings also pass the spectral screen.

## Physics

Visible water, bank shapes and a documented gauge support a branch-level investigation. The photograph does not establish channel depth or passage through a control structure.

## Prediction

These are later spatial checks with no temperature scores.

## Decision

Retain the imagery as context. Require mutually supported centerline and bed information before changing any links.

## Limitations

Multiple dates may appear in a mosaic. These 2022 observations do not reconstruct 2016–17 water levels, prove gate state, determine bathymetry or identify a measured current.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the imagery as context. Require mutually supported centerline and bed information before changing any links.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-aerial-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-aerial-20261229.json)
