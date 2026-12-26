"""Upstream ordering, release changes at splits and ungauged tributary flows.

A downstream gauge already includes upstream tributaries. Below the last
gauge, the receiving field must explicitly include each tributary's routed
mouth flow. This is a modelled mouth boundary, not a new observation there.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from graphlib import CycleError, TopologicalSorter

from .region import Region


def _outlets(region: Region) -> dict[str, list[dict]]:
    """Only routed rivers depend on other rivers here. Tidal nodes may loop."""
    edges: dict[str, list[dict]] = {r["id"]: [] for r in region.reaches if r.get("kind") == "river-routing"}
    for h in region.handoffs:
        if h["from"] in edges and h["to"] in edges and "node" not in h:
            edges[h["from"]].append(h)
    return edges


def downstream_order(region: Region, starts: Iterable[str] | None = None) -> list[str]:
    """Order all rivers, or just those affected by edits, upstream first.

    Compute distance to the farthest outlet once per reach, working from
    downstream to upstream. A split must precede both branches, even if the
    first branch in the file is shorter. Preserve configuration order on ties
    for publication and the historical alphabetical tie-break for edits.
    """
    edges = _outlets(region)
    pending = list(edges if starts is None else starts)
    graph: dict[str, list[str]] = {}
    while pending:
        source = pending.pop()
        if source in graph:
            continue
        if source not in edges:
            raise ValueError(f"unknown routed river {source}")
        graph[source] = [h["to"] for h in edges[source]]
        pending.extend(graph[source])

    depth: dict[str, int] = {}
    try:
        for source in TopologicalSorter(graph).static_order():
            depth[source] = max((depth[target] + 1 for target in graph[source]), default=0)
    except CycleError as exc:
        raise ValueError("routed river cycle " + " -> ".join(exc.args[1])) from exc
    return sorted(edges if starts is None else sorted(graph), key=depth.__getitem__, reverse=True)


def routed_changes(
    region: Region, source: str, change: list[float], share: Callable[[dict], float],
) -> list[tuple[str, list[float]]]:
    """Distribute a signed mouth change using the cycle's measured split.

    The viewer supports a two-way split. Resolve both shares before handing
    off any water. Reject missing or inconsistent data rather than sending
    the whole change down whichever branch happens to appear first.
    """
    outlets = _outlets(region)[source]
    if not outlets:
        return []
    if len(outlets) == 1 and "share" not in outlets[0]:
        return [(outlets[0]["to"], change)]
    if len(outlets) != 2 or len({h["to"] for h in outlets}) != 2 or not all(h.get("share") for h in outlets):
        raise ValueError(f"{source} requires two distinct branches with measured shares")
    a, b = outlets
    left, right = share(a["share"]), share(b["share"])
    if not (0 <= left <= 1 and 0 <= right <= 1 and math.isclose(left + right, 1, abs_tol=1e-9)):
        raise ValueError(f"{source} has inconsistent branch shares {left} and {right}")
    first = [q * left for q in change]
    return [(a["to"], first), (b["to"], [q - part for q, part in zip(change, first)])]


def tributary_inflows(
    region: Region,
    reach: str,
    last_gauge_m: float,
    length_m: float,
    steps: int,
    done: Mapping[str, tuple[Sequence[float], object]],
    join_at: Callable[[str, str], float],
    *,
    last_field_mid_m: float,
) -> tuple[list[tuple[float, Sequence[float]]], list[dict]]:
    """Return full routed flows that no receiving gauge has already counted.

    ``done`` is from this publication's common time grid, including any what-if
    change. Such changes must not be added again to these inflows. Handoffs to
    network nodes and split shares describe other interfaces, not tributaries.
    A missing required tributary fails this reach instead of silently inventing
    zero flow; the publisher reports it in the cycle's existing failure ledger.
    """
    rivers = {r["id"] for r in region.reaches if r.get("kind") == "river-routing"}
    inflows, assumptions, seen = [], [], set()
    for h in region.handoffs:
        source = h["from"]
        if h["to"] != reach or source not in rivers or "node" in h or "share" in h:
            continue
        at = join_at(source, reach)
        if not math.isfinite(at) or not 0 <= at <= length_m:
            raise ValueError(f"{source} joins {reach} outside its routed length: {at} m")
        if at <= last_gauge_m:
            continue
        # The existing routing field adds an inflow at the first midpoint
        # downstream of it. A terminal half-cell has no such field sample;
        # do not claim to have added water that model.build would omit.
        if at > last_field_mid_m:
            raise ValueError(f"{source} joins {reach} beyond its last flow sample; extend the routed grid")
        if source in seen:
            raise ValueError(f"duplicate tributary handoff from {source} to {reach}")
        seen.add(source)
        if source not in done:
            raise ValueError(f"{reach} requires routed flow from {source} below its last gauge")
        flow = done[source][0]
        if len(flow) != steps or any(not math.isfinite(q) or q < 0 for q in flow):
            raise ValueError(f"{source} mouth flow must be finite, nonnegative and cover this cycle")
        inflows.append((at, flow))
        assumptions.append({
            "input": f"routed tributary: {source}",
            "how": f"its modelled mouth discharge added at {at / 1000:.1f} km along {reach}, "
                   "below the last gauge, and carried downstream at the existing wave speed; "
                   "includes any what-if change once; ungauged intervening gains and losses remain unresolved",
        })
    return inflows, assumptions
