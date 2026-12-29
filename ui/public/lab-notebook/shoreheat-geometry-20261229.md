# Where does each coastal thermometer sit in the modeled water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-geometry-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

The two NOAA pier locations have marine mesh support. Neither USGS slough location does.

## Question

Do the station positions fall in a resolved tidal channel, a small side pool or a mesh gap, and is an air-only reservoir a physically credible comparison?

## Method

Interrogate the archived survey-based 2021 coastal meshes at the published NOAA coordinates and the USGS donor locations. Use original triangles, node depths and tidal connectivity. Report the actual containing triangle or the nearest point on a wet triangle, phase-averaged local depth, and wetted fraction on a 250 m and a 1 km disk. Sample a regular lattice of 25 m spacing and repeat at 50 m. Keep different resolutions separate.

Use available earlier imagery if it covers the stations at suitable scale. Read public pier descriptions to distinguish a probe on a pier from the open channel. Preserve unsupported time and depth claims. Do not feed a nearest wet displacement into the thermometer scoring.

## Measured

Compare local depths and support across grids. Do not treat a displacement over 250 m, tiny resolved fraction, or cross-grid disagreement in depth as proof of a representative water column. Mesh shape must remain explanatory and cannot tune temperatures.

## Results

The two connected pier cells contained the reported coordinates on the original, shoreline-refined and full meshes.

Alviso Slough station 11169750 lay 50.36 m outside the connected mesh. Station 372525121584701 on the feeder lay 684.59 m away.

At the feeder, none of 317 samples within 250 m lay in model water. Mapped water covered about 28% of those samples.

## Physics

Proximity to a hydrographic edge does not establish horizontal support. The thermal model uses independent station histories.

## Prediction

There is no evidence here for assigning a temperature observation to the nearest modeled cell.

## Decision

Keep the true thermometer coordinates. Check individual waterway routes before proposing a hydraulic link.

## Limitations

The survey and instrument clocks differ. A triangle depth represents bathymetry, not the effective heat capacity or the depth of a thermometer.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the true thermometer coordinates. Check individual waterway routes before proposing a hydraulic link.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-geometry-20261229.json)
