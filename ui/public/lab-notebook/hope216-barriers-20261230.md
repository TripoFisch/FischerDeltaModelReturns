# Can mapped barriers protect a conservative fringe calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-barriers-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Connected storage reduced total errors on all four wet views at constant volume. The water moves out of the core and the interior fit worsens.

## Question

Can a connected storage curve add missing wet margins without erasing levees or artificially adding water?

## Method

Read publicly documented agency maps in the same New Hope window. Prefer documented levees and railway or road structures. Intersect independent hydrographic lines and the county polygon. Do not infer a culvert, pump or pass from a road crossing. A contemporary line can flag uncertainty but cannot describe a 1986 operation.

Build a portable storage calculation on regular elevations, seeded only on existing active ground. Permit new pixels reached below the level with no mapped barrier between. Keep all source cells unchanged. For depressions behind a sill, test a conservative alternative with a rising effective bed equal to the minimum connecting elevation and cap fringe storage conservatively. Do not debit a new withdrawal. Check exact volume, dry limits, ordering, reversal and explicit barriers using artificial examples.

Hold the same original survey volume as the earlier reconstruction. Compare mainland-only, unrestricted interior, accessible fringe and barrier-screened predictions against the same district and multiple dates. Include a one-cell barrier-width stress. Do not use outside water flags to initialize or adjust heights. Compare baseline interior harms with missing fringe benefits.

## Measured

Report extra support, added storage, compensating level change, falsely wetted and missed labels by date over all usable ground and beyond a one-pixel edge. Use no stage setting or physical default. Require no increased total errors on any date and a lower sum over both April dates versus the unextended calculation before considering a guarded transfer test.

## Results

The public levee and embankment lines each track the same 27.10 km inside the district. They pass 9.3 m from the reported failure. The public survey shows 8.37 km of railway and 34.00 km of road, with 98 crossing drains inside, 60 of them within 30 m of mapped USGS canals. No pump or pipe-gate feature was returned. These counts do not establish operation.

The four-face routing keeps the original core and charges only connected storage above the lowest pass. On 21 March it moved 135,515 m³ to the edge at the expense of the interior. This lowered the equilibrium level by 5.7 mm. A further 2,433 m³ below the controlling saddles was deliberately omitted.

Across 14 March, 21 March, 6 April, 22 April, 8 May and 24 May, total errors changed by −8, −31, −22, −4, 0 and 0 pixels. The original core worsened by 32, 27, 11 and 13 on the four wet dates. Unrestricted pooling changed errors by +30, +25, −12, +1, 0 and 0 and failed.

With a wider barrier mask total errors changed by −15, −39, −19, −7, 0 and 0. Mapped lines alone tied the unblocked four-face candidate in count. These scores do not identify which line blocked the 1986 flood.

The highest budget discrepancy was below 0.000001 m³. An independent connected-component flood reproduced the priority-path mask. Dry starts, sealed cells, saddle paths, rotated grids, invalid inputs and 162 fill or drain levels passed.

## Physics

Storage above a connected saddle can be inverted without a jump at the first wetting. The same water cannot fill both the core and added ground. Actual depressions may trap water as the level falls.

## Prediction

This screen estimates the original volumes from the same views. It measures mapped placement at fixed volume. Only subsequent earlier-input studies test prediction.

## Decision

Keep the reversible calculation as an executable research control. Its total-error gate passed, but the core paid a price. Test earlier-input predictions before any use in the solver.

## Limitations

A quasi-static stage-volume test supplies neither breach momentum nor pump operation. Unknown line dates and present terrain limit historical interpretation. All dates belong to the existing 1986 development event.

Levees and transport embankments may have changed. Road or railway centre lines cannot establish their crest elevations or the state of a crossing. The method has no dynamic inflow, hydraulic resistance or trapped water.

## Reproduction

Use the separate survey and event archives described in the field guide, with the earlier event, partition and optical data beside each other. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_geometry_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:29:30.430546+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T15:41:43.648839+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-barriers-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-barriers-20261230.json)
