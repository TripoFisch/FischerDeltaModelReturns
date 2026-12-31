# Do the riverbank at Sherman Island and the pump at Tom Paine sample a whole waterway?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-survey-sections-20261231.html) · Delta section sampling · 2026-12-31 · completed

Surveyed local water improved Sherman Island in five starts. At Tom Paine the platform sits near a three-pixel channel edge, and the detailed reading did not beat the channel average. At the other 23 gauges error rose from 369.43 to 389.00 µS/cm.

## Question

Does a sample constrained by the measured section and its own bank agree with a gauge more often than a full-reach average? Does the present model allow a junction mixture to enter a sensor report where no water can arrive from that node?

## Method

Use the 43-site frozen registration, both archived Delta axes and the verified DWR 10 m terrain model. Obtain independent aerial views at Sherman Island and Tom Paine Slough only. Verify DWR monitoring information and document what is known about structures. Retain all geometry and survey input hashes. Do not infer water, current or structure state from color alone.

Project each verified point onto its own named polyline in NAD83 UTM 10N. Examine transverse sections normal to the line at the nearest point using a 100 m local chord, shortened at ends. Retain only the contiguous wet span containing the axis. Use +0.5 m NAVD88 as a static sensitivity plane and repeat at 0 and +1 m. Exclude unresolved, dry, disconnected or truncated sections. At least three independent terrain pixels across a section are needed to estimate a width. Require the registered gauge to be within the wet section or within one pixel of the edge. None of these planes constitutes a stage forecast.

Preserve the earlier transport inputs and at all previously eligible points compare the official-style volume mean, assigned-cell sample and two fixed observation operators. Use the model cell containing the independently mapped point. Separately average cell concentrations over the water within half a surveyed width upstream and downstream. Weight by overlap volume and truncate at each end. Exclude all cells from neighboring channels. Use no measurement to adjust coordinates, width, labels or acceptance. Never extrapolate a dry or unverified station.

Lock new outputs before reading observations again. Use the exact earlier observation and lead rules. Verify the original channel and cell estimates, mass residual, all matching QUAL inputs and three direct benchmark starts. Report support at all three levels, improvement count, fraction worsening by over 5%, and changes with and without Sherman. Report the two selected sites separately from the remaining 32 earlier position-qualified stations.

Require both selected sites to have eligible measurements, lower error at both sites, a majority of other station-start wins, improved mean and variation on those other sites, and no aggregate loss on the reserved subset. If finer geometry is unsupported, record the missing evidence and stop short of a numerical claim there. The 17-site result that prompted this test makes these comparisons exploratory. Do not alter the 06 UTC prospective records or propose an operational change based on reused dates.

Check finer DWR grids at the two named sites, where available. Use the same axis and three comparison planes. Do not replace the 10 m selection rule. Report when the 2 m bed, bank or coverage disagrees, and when a bank point could be a platform rather than the submerged intake. Test an additional conservative summary excluding every dry marker pixel. For the terminal junction report the sign of water and external sources separately, without inferring gate operation from imagery.

## Measured

Mapped offset, assigned distance, area, wet span, edge proximity, survey support and continuity, named gate and terminal topology, locked forecast and station errors.

## Results

Registered after the previous operator screen and review of DWR field documentation. The August through November outcomes at these stations have been used before. No new terrain analysis had been performed.

The 10 m terrain grid places the Sherman Island marker about 297 m off the model axis and about 154 m inside the contiguous bank. The two available 2 m northern products end before that position. At Tom Paine DWR identifies a bank platform. At +0.5 m NAVD88 the 2 m survey places it about 2.53 m beyond the wetted interval. None of the static levels determines actual intake submergence.

With 170,939 observations in 132 eligible cases the local estimate won 45 times and raised overall RMS from 393.15 to 403.08 µS/cm. All three static levels and the stricter wet-marker subset lost. The original and reconstructed channel estimates and inventory residuals were identical.

Sherman Island improved from 996.72 to 779.68. Tom Paine went from 368.39 to 369.99. Across nine common DSM2 comparisons the original mean had 447.21 against 571.60, while the local estimate had 591.06 and lost all nine. The two selected sites do not have matched reference traces.

The modeled terminal source at node 151 supplies 3 cubic feet per second continuously, while the local withdrawal and seepage vary. Its physical attribution warrants a separate test. This was not a measured gate or drainage schedule.

## Physics

A narrow bank intake and a wide tidal river sample different water. Estimated sectional width can indicate where unresolved mixing or mapping errors matter. DWR documents the Tom Paine sensor on a north-bank pump platform and a gate system on the slough. Substituting a downstream junction concentration on outflow can wrongly swap in water from other channels. Bed elevations and aerial color cannot tell us the speed or the operating gate state.

## Prediction

Averaging only local water over a footprint of one connected channel width, without extrapolating through a junction, should preserve the gain at Sherman while limiting the damage at Tom Paine. A second test uses the volume containing the surveyed position directly. Neither should be accepted if other qualified stations lose overall.

## Decision

Reject the section-sized averaging window for the general model. Preserve existing fields and scoring. Investigate Tom Paine’s modeled terminal water and drainage separately, and seek independent sensor depths and flow across the Sacramento River.

## Limitations

A terrain model is a composite of surveys at different dates. A 10 m raster can miss a narrow channel, culvert or intake. The precise sensor depth, waterline, bank works and 2026 gate operation require separate records. The proposed local aperture is a sensitivity to mixing scale, not a literal meter footprint.

## Reproduction

Preserve the first imagery and terrain receipts, the original concentration seals, and the subsequent section-based estimates as distinct artifacts.

## Record history

- 2026-12-31 · Registered the terrain, physical constraints and remaining-site tests before pulling new imagery or measuring cross sections.
- 2026-12-31 · The 10 m terrain puts the Tom Paine platform on a bank beside a three-pixel channel. Register a separate check against DWR’s 2 m South and North Delta survey grids before using them. Preserve the registered 10 m comparison and label dry marker pixels near the edge separately.
- 2026-12-31 · The North Delta 2 m survey ends 1.89 km east of the SSI point. Check the smaller Sacramento River near Decker Island sheet for coverage. Check the separate South Delta terrain-inclusive sheet where the water-only edges are masked. Keep all 10 m choices unchanged. Additional fine grids are corroboration only.
- 2026-12-31 · Reproduced the original fields and verified the common package. Rejected a general change at all three static levels after the supplementary field checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-survey-sections-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-survey-sections-20261231.json)
