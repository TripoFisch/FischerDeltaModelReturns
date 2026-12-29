# From a surveyed bed to a measured discharge

## Field source

Wark's [Glasgow thesis](https://theses.gla.ac.uk/75709/) describes British field sections on PDF pages 104–106. Appendix 4 gives the data layout and gauging inputs on pages 480–491. We used only the measured stage and discharge pairs and the profile and zone information. No author's numerical discharge prediction is used as an observation.

* The Blackwater at Ower, Main sections 6 and 14, Ouse, Tees and Torridge use observed pairs. The source describes the Severn values as averages of three and Trent as running averages of three. Repeated Trent levels are retained as distinct measured flows and stay on the same side of a stage split.
* The second Severn input file repeats the same surveys with different roughness assignments. The second Torridge file is a subset of the first. The parser checks profile and measurement agreement before excluding these duplicates. Scan A4.8 confirms the missing exponent on the repeated Severn slope. Scan A4.11 shows a stray dot before one Trent flow. Both repairs are explicit and restricted to those source fields in lt_sources.py.
* The Blackwater and Tees have nearby control structures. The local uniform-flow assumption is especially questionable there. Penk is omitted as documented by the author. The surveyed profile and marked controls are fixed before scoring. We use the reported extent except on Trent and Torridge, where the source identifies a flood-bank conveyance limit. Isolated wet pockets do not carry flow in the primary calculation. The distinct sensitivity includes them without a flow path across dry ground.

## Lateral momentum

At a supplied stage, clip every bed segment to the waterline. Integrate area under the horizontal surface and preserve actual bed perimeter. A vertical step belongs only to the deeper adjacent strip. Split at the surveyed vertices and main-channel and roughness-zone boundaries in addition to the nominal lateral mesh. At a partially wetted outer edge the wetted strip ends at the computed shoreline.

Per unit density and streamwise length, each cell has a gravitational driving force gAS. Manning resistance is g n² P U² / R^(1/3), where A is water area, S energy slope, P wetted perimeter, R the cell hydraulic radius and U its average downstream speed. The independent-cell calculation applies no lateral stress. The earlier two-zone controls treat the core and floodplain as two parts. Their original 18-development-section flow predictions must agree with the reconstructed controls.

For a wet face of common height D, the velocity-gradient trial uses eddy viscosity λD√(gSD) and face stress proportional to viscosity times D times the transverse speed gradient. The 0.16 coefficient is the primary trial. Wark's equations 4.2 and 4.3 on page 107 motivate the two diffusion variables. In the alternative flux trial the gradient acts on local depth times speed. These are our own finite-volume tests with explicit face choices. They do not replicate the original author's solver.

The equations use a tridiagonal Newton step in speed or in discharge per unit width. Every interior stress enters two cells with opposite signs. Conservation alone cannot show whether the internal stress dissipates energy. We compute stress times speed contrast at each interface and check the total work against driving and bed dissipation. In a stepped section, unit discharge and speed can have opposite gradients. The wrong sign can increase kinetic energy.

## Scoring boundaries

The [transfer protocol](design.md) defines all splits. Scores in flow files use supplied stage. Upper-level correction only multiplies the resulting discharge by a scalar derived at lower stages. The named archive roughness diagnostic may already contain information about the observations. It is excluded from fair ranking.

In the area files the supplied variable is observed discharge. A surveyed profile converts area into an equivalent water level, using a table on the survey range with additional points near each vertex. Levels with several possible solutions, missed brackets or unresolved jumps receive an explicit failure reason. No extrapolation beyond the surveyed rating range is counted as a success. These are estimates at measured flows. There is no time sequence, weather forecast or measured travel time in this comparison.
