# Did simplifying the shoreline turn a wet contact into a dry straight line?

Straight segments at crossings 51, 295 and 542 have zero positive length inside the original triangles. The largest Suisun residual occurs at node 53,499 beside crossing 51. A simplified chord can be just outside the footprint even when the original boundary is present. Conversely a genuine tidal cut can run through the interior of a larger water domain. Resolve this distinction before diagnosing a blocked inlet.

## Topology and shape tests

For each declared Delta edge follow the original directed exterior from the corresponding start node, keeping water on the same side as the retained edge. Require a connected exterior chain ending at the other retained node. Distinguish absent, internal, opposite-direction and implausibly long paths. Do not choose the shorter path against the direction. Keep the exact contact as a control. Use a primary geometric screen of no projection reversal, no repeated original half-face across accepted lines, length within 1% and maximum displacement under 1 m. Also report a looser screen of 10 m with the same topology and length limits. Neither is hydraulic proof. Check water-side and dry-side parallel shifts of 0.1, 1, 5 and 10 m as a sensitivity for the straight segment. Never infer the flux of a shifted section by assigning the original normal blindly.

Compare the base display shoreline using the unmodified existing polygon file only. Record locations, widths, possible wet portions and shoreline disagreements. No field, atlas or imagery retrieval. Do not treat a display screen as water depth or a hard source boundary. Extend the location check to the strongest unmatched exterior volumes in South Bay as a second geography, retaining their original water levels, coordinates and role uncertainty.

## Pressure and transfer test

Re-evaluate every complete recovered exterior group with the true source half-faces, pressure vertices and their area-integrated change. Retain all directly supported crossing controls and the opposing orientation test. Keep openings with common vertices together and report any contact sharing a vertex with unsupported adjacent crossings. Do not add a river to a source wall without a pressure and transport response. Compare the recovered pressure-implied input, the projected source edge velocity and the actual issued network input over the same intervals. Explicitly distinguish unmeasured, analytically required volume from available forecast values. Keep the original pressure volume water and Delta network data unchanged.
