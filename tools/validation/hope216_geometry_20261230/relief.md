# Can finer relief place the retreating shoreline more accurately?

Registered 2026-12-30T15:16:56.508244+00:00 on the 2.1.5 research tree.

Will the shape of each actual sensor footprint improve placement of New Hope water on unseen fields as the flood drains?

Use the six previously opened New Hope scenes from March to May 1986. Keep the corrected raster scale, same alternating field tiles, cell coverage and majority and 90 percent water definitions. Use the earlier two scenes to initialize each comparison. Score the next eligible broad scene on the opposite tiles only. April 6 and April 22 test the decline. May 8 checks residual pooling.

Keep the earlier fixed external withdrawal scale and earlier-image volume change as separate controls. First assemble a one-metre relief distribution if a complete suitable surface exists. Otherwise use the available original terrain. Use actual Landsat footprints as the independent sampling geometry. Compare to the older corrected fine grid without altering its volumes.

Two alternatives are a local ground median within each sensor footprint to blunt high embankments and isolated drains, and an area-weighted wet fraction using all supported samples. For a high-risk alternative test a one-pixel optical mixing kernel with half the weight at centre and the rest equally spread across the four nearest neighbours. Also test a wider eight-neighbour kernel and a strict unmixed control. Do not tune scales to photos. Never feed the target water flags into a prediction.

Score paired false wet and false dry counts, intersection over union, absolute wet fraction errors, gains and harms by spatial half, date and definition. Verify identical controls, constant-field limiting cases and conservation before testing. Require lower pooled April binary error at each date under both definitions, no worse May pooling, and no harm to either spatial half before recommending further transfer. Report mixed outcomes and failed alternatives.

The geometry is independent of satellite water classification. The same storm has been examined previously. Satellite footprint, horizontal positioning and post-event terrain are sources of uncertainty. No release change, held-out observations or forecast claim.
