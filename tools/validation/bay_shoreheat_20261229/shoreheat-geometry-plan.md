# Where does each coastal thermometer sit in the modeled water?

Do the station positions fall in a resolved tidal channel, a small side pool or a mesh gap, and is an air-only reservoir a physically credible comparison?

## Design

Interrogate the archived survey-based 2021 coastal meshes at the published NOAA coordinates and the USGS donor locations. Use original triangles, node depths and tidal connectivity. Report the actual containing triangle or the nearest point on a wet triangle, phase-averaged local depth, and wetted fraction on a 250 m and a 1 km disk. Sample a regular lattice of 25 m spacing and repeat at 50 m. Keep different resolutions separate.

Use available earlier imagery if it covers the stations at suitable scale. Read public pier descriptions to distinguish a probe on a pier from the open channel. Preserve unsupported time and depth claims. Do not feed a nearest wet displacement into the thermometer scoring.

## Evidence and decision

Compare local depths and support across grids. Do not treat a displacement over 250 m, tiny resolved fraction, or cross-grid disagreement in depth as proof of a representative water column. Mesh shape must remain explanatory and cannot tune temperatures.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

The survey and instrument clocks differ. A triangle depth represents bathymetry, not the effective heat capacity or the depth of a thermometer.
