# Which location on each modeled channel matches the station?

Registered 2026-12-30T15:56:29.171730+00:00.

At the six temperature sites, are the locations used for conductivity, temperature and sediment consistent with the mapped instruments and with each other?

A station identifier can survive relocation or be assigned different distances by different studies. In a long tidal reach those interpretations can differ even when the modeled channel is correct.

This is a separate geometry audit following [the paired density diagnostic](density.md). No time series, outcomes or additional dates are needed. Compare site identifiers, channel numbers, reach distances in feet and projected position on the historical DWR centerlines for the six CDEC stations. Use the same frozen geometry archive digest as the earlier Turner work. Orient each line from its designated model upstream node. Convert channel feet to fractional distance on the hydraulic element, then apply to the cumulative projected length, avoiding a direct assumption of equal survey and model lengths. Retain an unscaled arc-length alternative. Do not silently clamp distances outside the element.

Use only existing CDEC coordinates from the region X2 configuration and the earlier Turner map receipt. Preserve other sites with missing coordinate evidence. Compute fitted centerline and actual map gaps as separate quantities and compare with a direct model distance interpretation. Check the nearest network line to identify possible alternative alignments. Flag a model-position conflict exceeding 100 m as worth checking, without asserting survey error or sensor separation. Flag one interpretation as nearer only if its position is at least 100 m closer under both length conventions. Do not move a station or alter a model. The whole-channel thermal score has no subchannel location and is unchanged by these comparisons.

See [shared controls and decision criteria](design.md).
