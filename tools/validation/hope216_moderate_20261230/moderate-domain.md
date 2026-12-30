# Is one gauge being scored on another river?

Registered 2026-12-30T16:50:36.569843+00:00 on the 2.1.5 research tree.

How much of this window belongs to Sacramento River or other channels instead of the measured bypass?

Inspect intersecting USGS flow lines and hydrography polygons in the earlier EPSG 32610 grid. Assign a polygon to a named flow only on a verified feature identifier match or positive line length inside the polygon, never nearest name alone. If multiple names occur, mark it ambiguous. Report areas, distances from the verified gauge coordinates and whether those coordinates lie inside a matched polygon. Use four-face components with mapped levees and embankments removed as a separate domain test.

Define a same-domain mask before scoring using the gauge-side barrier component and omit only confirmed other named channels. Compare this with the unmodified complete grid, a separate other-river mask, and the 300 m mapped Tule corridor as a proximity diagnostic. Retain all original scores. Use the training folds, later ordinary seasons and the 2023 stress seasons separately. Do not fit any new stage rule. Compare fixed original terrain, static map and prior occurrence map at low flow. Report how much wet water lies outside the gauge component and in other named areas.

A claim of wrong spatial attribution requires both an independent hydrographic link and clear spatial separation from the gauge. Preserve overlap and ambiguous area. Retain high-flow results in the original score. Do not use eligibility changes as evidence of model improvement.

A surface-water line through a polygon is evidence of location, not a guaranteed operational connection. The absence of a mapped levee gap is not proof that a culvert is closed. No model domain or live scoring changes.
