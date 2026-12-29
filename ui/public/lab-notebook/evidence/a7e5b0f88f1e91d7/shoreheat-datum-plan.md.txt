# Do wetting thresholds change support around the thermometers?

How much does the choice of depth field change which side of the modeled bank the instrument appears to occupy?

## Design

As part of the map check, inspect both available depths at each node. Compare the mesh hydraulic depth with native source-node depth if available and keep these separate. Use projected positions in UTM zone 10. Interpolate depth linearly within each triangle. Require at least 0.1 m of water and an ocean-connected graph of neighboring nodes with depth at least 0.1 m. Check topology independently of the station records.

Compute the zero-level geometry, plus 16 evenly spaced phases of a spatially flat 1 m amplitude tide as an explicit sensitivity. Keep exact mean-level distance to the nearest connected wet triangle or clipped section thereof and projected coordinates. Keep separate occupancy fractions and average positive depths for each resolution around each site. Compare with mapped water in the same projected footprints. Do not use measured temperature to select a depth.

## Evidence and decision

Mark any station on land under that geometry as unsupported. Report the spread of mean depths on supported phases and whether the two depth conventions change support. Require overlap rather than relying on nearest assignment.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

The spatially uniform tide is a geometric probe. The source convention, reference surface, storage and any intervening berm all limit the meaning of the point calculation.
