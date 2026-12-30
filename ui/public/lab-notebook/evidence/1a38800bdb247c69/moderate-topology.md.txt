# Will polygon repair silently move the shoreline?

Registered 2026-12-30T16:51:54.295845+00:00 on the 2.1.5 research tree.

Can the independent hydrographic key check survive a source ring that fails geometry validation?

For each invalid geometry compare the original all-touched 10 m mask with its explicit GEOS linework make-valid result, keeping only polygonal parts for hydrographic area. Require identical masks in this test window and identical point containment at the station using independent ring and polygon tests before overlap is measured. Require an exact area identifier on any link used for exclusion. No edits to parent sources.

Retain validity explanations, count changed pixels, compare original polygon position by raster cells, compare named flow centreline membership and check identifiers independently of polygon repair. If the check fails constrain conclusions to the identifier and raster masks only.

Report all invalid geometries and defects. A mismatched pair or disagreement in the station test is unresolved evidence. Do not use a repaired boundary for any form of production change.

A local match does not establish the integrity of the complete source polygon or its original survey.
