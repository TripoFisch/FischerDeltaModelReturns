# What happens to the fast current and shallow water when the Bay grid gets smaller?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-resolved-corridors-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Keeping the original water transfers restored the channel’s speed and reduced the San Pablo flow discrepancy. A narrow island gap, salt transport and the Delta handoff still need independent tests.

## Question

How much of the weakened North Bay channel and excess flow on the flats comes from averaging currents? Can Sturgeon preserve the source’s water budget across other reaches and the shoreline?

## Method

Pair 14 original NOAA SFBOFS profiles with the corresponding published Sturgeon issue on 31 December 2026. Compare 13 complete hourly changes and four matching salt and temperature profiles. Use no observation or later forecast to construct a transfer.

Use the seven existing San Pablo survey sections, 28 sections farther east and six in Central Bay. Withhold a survey endpoint and seven sections on a route with a gap. Check the complete original pressure volumes separately from retained triangles.

Compare the issued velocity with integrated normal transport before averaging. Test direction limits, opposing flows, vertical groups, wet-neighbor tracer gradients, bank storage, two connected volume partitions and the forcing at every Delta cut.

## Measured

Speed across the channel, water carried in each direction, volume remaining after storage and transfer, support at the banks and the error in representing the source’s salt and temperature transport.

The original forecast is the numerical reference. Comparing a represented current with its own original source measures information loss. Independent forecast accuracy remains unscored.

## Results

The core at least 10 m deep carried 0.523 m/s in the source and 0.484 m/s after the issued averaging. The bounded reconstruction recovered 0.523 m/s. Across seven San Pablo sections the discharge difference fell from 2,523 to 55 m³/s RMS. Changing only the depth gave 2,431. In 28 eastern sections the bounded result improved from 2,354 to 68.

On the same wetted triangles, the San Pablo storage discrepancy decreased in 1,454 of 1,456 cells. The area-weighted RMS went from 4.690 to 0.538 m/h. This is unexplained water volume divided by cell area and time. A tide-height forecast needs a separate comparison against gauges.

Keeping whole connected pressure volumes also helped. On 703 complete San Pablo volumes the same-support RMS was 1.882 m/h in the issued field and 0.030 using the source element depth. On 250 eastern volumes it was 3.383 and 0.057. The wider Suisun area remained at 1.558.

At a 94 m model gap between two triangular islands, the bounded result made the current difference worse. Several attempts to preserve the original pressure rates and limit speeds were infeasible or harmed other areas. At 71 mostly wet omitted pockets the apparent wall flow largely cancelled within each pocket. Blanket bank closure worsened South Bay.

A two-layer partition following the velocity change cut the loss of two-way shallow flow from 8.51% to 0.34%. Total shallow temperature transfer still moved farther from the source. Four groups with limited tracer slopes helped individual San Pablo links but lost to a centred estimate for net transfer into the cells.

Three Delta contacts had no common water along their straight model edges. The original boundary at channel 51 bends 8.92 m away from the chord. That small storage difference could not explain the mismatch at junction 46. Other branches offset much of it. At the wider control including all 25 crossings, the original pressure requirement differed from supplied river flows by 2,086 m³/s RMS over 13 intervals. The already issued Sturgeon edge integral differed from the network by 153 m³/s.

## Physics

The averages weaken the deep core and spread its current over nearby flats. Transferring signed water first improves storage consistency in both regions. Direction limits, irregular banks and separate river forcing still matter. No single depth or gradient choice passed every test.

## Prediction

N/A. Comparison with a reconstructed source field gives no forecast or competitor ranking. Future testing needs independent, depth-resolved current profiles and time-integrated inlet flows.

## Decision

Retain connected pressure volumes and vertical groups for further controlled experiments. Keep the current release unchanged. Survey the island gap, verify the river openings and test multi-step tracer stability before using this transfer in a forecast.

## Limitations

One forecast cycle covers part of a tidal sequence. Its 14 hours cannot establish the performance of a 14-day forecast. The original solver’s time-integrated face discharges were unavailable. The two models also use different river forcing.

The survey records contain sampled totals and carry historical datum uncertainty. The display polygons screen apparent gaps only. They do not establish navigation depth or hydraulic connectivity. The wider junction experiment includes a detached arc up to 161 m off its chord.

No measured current, temperature, salt or biological observation was scored. The tracer experiments tested instantaneous transfers without an evolving multi-day concentration field.

## Reproduction

The reproduction guide identifies all original frozen inputs and gives the full command sequence. The bundled evidence checks need only the Python standard library. Eight independent analytic tests check overlap, orientation, signed volume, layered counterflow and bounded reconstruction.

All 19 numerical reports were regenerated from the frozen inputs and matched byte for byte. Published files, operating schedules and model defaults stayed unchanged.

## Record history

- 2026-12-31 · Registered the San Pablo and geographic transfer protocol at 2026-12-31T10:37:47+00:00.
- 2026-12-31 · After locating the frozen sections and geometry, registered the four official sub-bays, two bank lines, section support and tidal storage checks at 2026-12-31T10:40:12+00:00.
- 2026-12-31 · Registered a separate omitted-water and mapped-island test after checking apparent losses and tidal storage at 2026-12-31T10:45:57+00:00.
- 2026-12-31 · Registered midpoint, coupled star and relaxed circulation alternatives after observing a localized penalty for speed limits at 2026-12-31T10:49:16+00:00.
- 2026-12-31 · Registered polygon repair, base-map sensitivity and aggregation checks before further spatial interpretation at 2026-12-31T10:49:27+00:00.
- 2026-12-31 · Registered layer grouping and adaptive interfaces after finding opposed shallow currents at 2026-12-31T10:53:56+00:00.
- 2026-12-31 · Registered independent two-grid redistribution after local circulation failed in the San Pablo corridor at 2026-12-31T10:56:13+00:00.
- 2026-12-31 · Registered whole-vertex partition and the between-bank contact after inspecting the deep-cell topology at 2026-12-31T10:59:51+00:00.
- 2026-12-31 · Registered wet-link transfers and tracer reconstruction after identifying cancellation from many differently oriented boundary faces at 2026-12-31T11:04:53+00:00.
- 2026-12-31 · Registered a check of frozen Delta supplies, provisional exposure and missing pressure-volume boundary terms at 2026-12-31T11:07:25+00:00.
- 2026-12-31 · Registered topology and offset tests for the three apparently dry straight cuts and South Bay transfer at 2026-12-31T11:10:19+00:00.
- 2026-12-31 · Registered a terminal-balance and storage sensitivity for adjacent openings after identifying their common pressure volume and network junction at 2026-12-31T11:12:09+00:00.
- 2026-12-31 · Registered two independent whole-volume cuts after finding a large difference in the two coupled river routes at 2026-12-31T11:14:04+00:00.
- 2026-12-31 · Completed the frozen audit with 19 byte-identical reproductions and eight analytic checks at 2026-12-31T11:23:59+00:00. Kept the pressure, shoreline, direction and tracer failures visible. No forecast change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-resolved-corridors-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-resolved-corridors-20261231.json)
