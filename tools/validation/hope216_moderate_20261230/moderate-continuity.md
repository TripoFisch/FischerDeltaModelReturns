# What if the invisible contour is inferred jointly across the whole shelf?

Registered 2026-12-30T16:39:08.608395+00:00 on the 2.1.5 research tree.

Will minimizing fragmented shorelines recover a contiguous, monotone margin without inventing a surveyed channel elevation?

Use the earlier 39 scene training set with each whole year omitted. For an image pixel p and a proposed wetting threshold, count false wet plus false dry predictions on training observations. Surface choice means minimizing that empirical mismatch cost, with ties preferring the nearest threshold to the mapped shelf. Place the new observation by whether its measured stage is above the chosen threshold. A broad river surface need not become wet at one single elevation for every subregion.

Equivalently for a proposed water level H, constrain the threshold to force a wet classification at H, or separately constrain it to be dry. Use the additional errors required by each choice as unary costs. Link adjacent shelf pixels through shared faces only. Penalize unlike states by half the cost of one mistaken date per unsplit shared face. Compare one-quarter and one as fixed weight sensitivities. Separate the two independently mapped sides as a no-edge alternative. The penalty regularizes spatial continuity, not hydraulic exchange. Compare a zero-penalty pixel fit. Test translation and order invariance, exact enumeration on small examples, no crossing a masked bank and monotone wetting with rising stage.

Compare partial placement, route-limited placement and the upper continuation at the highest ordinary channel stage. Keep the original estimates outside the shelf. Test an alternate map allowing unconnected water only on a mapped wetland or permanent water polygon to check isolated measured water separately. Do not create or infer a new exchange pathway.

Use the preceding allocation criteria, including no high-flow loss, both optical labels, six moderate dates and removing the strongest date. Any winner must also reduce pooled error against the earlier two-compartment routed placement. Preserve every arm. A purely visual smoother is not evidence for adding channel flow.

Wetting thresholds are censored by missing imagery and correlated labels. A spatial regularizer can favor a smooth but wrong shoreline. Disconnected observed water can have unmodeled origins. No depth, flow, tracer or forecast change.
