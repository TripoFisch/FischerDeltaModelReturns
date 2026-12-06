"""Discharge handed between routed rivers beyond the last receiving gauge.

A downstream gauge already includes upstream tributaries. Below the last
gauge, the receiving field must explicitly include each tributary's routed
mouth flow. This is a modelled mouth boundary, not a new observation there.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence

from .region import Region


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
