# Are Alviso’s out-of-mesh sensors physically on water?

Can contemporary aerial imagery distinguish an omitted channel from a thermometer projected onto dry land?

## Design

The geometry study found the two slough coordinates outside the connected mesh by 50 m and 685 m respectively. Inspect two [USDA 2022 NAIP](https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed) windows centered on the official locations. Keep 3.6 km squares projected to UTM 10 at 3 m per pixel. Four bands including near infrared, with the source products at 60 cm. Keep tile names, possible flight dates, dimensions, raw hashes and exact query strings. Restrict retrieval to two private images at most 8 MB each and two public tile indexes at most 256 kB each.

Independently inspect the original-color photographs and map overlays. Keep the same green and near-infrared water index at both sites. Report water-like fractions within 15, 45 and 150 m using thresholds 0 and ±0.08 with green above 30 and near infrared below 120 on the underlying 8-bit scale. Compare the mapped shoreline. Flag dark, reflective or ambiguous material and any possible bridge, gate or berm. Do not identify water from colour alone.

## Evidence and decision

A large out-of-mesh distance can justify inspecting a missing waterway only where imagery, published station description and/or mapped bank agree. Report disagreement explicitly. Keep this imagery as a later spatial check with no direct effect on the thermal forecasts.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

Multiple dates may appear in a mosaic. These 2022 observations do not reconstruct 2016–17 water levels, prove gate state, determine bathymetry or identify a measured current.
