"""River lines from OpenStreetMap, through the Overpass API: a global adapter,
for regions outside the United States, where the USGS's river network (NLDI)
does not reach.

A river's line is taken from its mapped waterways (the main stream of its
waterway relation, else ways tagged `waterway` =
river or canal, by name), joined where they share a node, and walked by the
shortest path from the point nearest a start to the point nearest an end. The
data are OpenStreetMap contributors', under the Open Database Licence: the
line built from them, as published, carries that attribution and licence.

References: ref:osm (references.toml).
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .http import USER_AGENT

SERVERS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
ATTRIBUTION = "© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)"


def query(ql: str, retries: int = 4, sleep=time.sleep) -> dict:
    """One Overpass query, tried on each server with back-off (the public
    servers turn requests away when busy)."""
    last = None
    for attempt in range(retries):
        for url in SERVERS:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": ql}).encode(),
                                         headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    return json.load(r)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                last = e
        sleep(30 * 2**attempt)
    raise RuntimeError(f"Overpass gave no answer: {last}")


def ways(names: list[str], bbox: tuple[float, float, float, float], get=query) -> list[list[tuple[int, float, float]]]:
    """The named waterways inside bbox (west, south, east, north), each as its
    nodes (id, lon, lat) in order. A river mapped as a waterway relation marks
    its main stream apart from side channels of the same name: its main stream
    is taken where there is one, else every way of the name (name by name: one
    river's relation does not stand for another's ways, #187)."""
    w, s, e, n = bbox

    def rx(xs):
        return "^(" + "|".join(x.replace("(", "\\(").replace(")", "\\)") for x in xs) + ")$"

    d = get(f'[out:json][timeout:120];relation["type"="waterway"]["name"~"{rx(names)}"]({s},{w},{n},{e})->.r;'
            f'way(r.r:"main_stream")({s},{w},{n},{e});out geom;')
    els = list(d.get("elements", []))
    found = {el.get("tags", {}).get("name") for el in els}
    missing = names if not els else [x for x in names if x not in found and None not in found]
    if missing:
        more = get(f'[out:json][timeout:120];way["waterway"~"^(river|canal)$"]["name"~"{rx(missing)}"]({s},{w},{n},{e});out geom;')
        els += more.get("elements", [])
    out, seen = [], set()
    for el in els:
        if el.get("type") == "way" and el.get("geometry") and el.get("nodes"):
            if el.get("id") is not None and el["id"] in seen:
                continue
            seen.add(el.get("id"))
            out.append([(nid, g["lon"], g["lat"]) for nid, g in zip(el["nodes"], el["geometry"])])
    return out




def outlines(elements: list[str], get=query) -> list[list[tuple[float, float]]]:
    """The edges of mapped areas (water), each element "way/<id>" or
    "relation/<id>" (a multipolygon), as lines of (lon, lat). A relation's
    member ways are given as they are, unjoined: a point is inside the area
    when a ray from it crosses its edges an odd number of times, which needs
    every edge, not whole rings, and holds for holes too."""
    kinds = {"way": "way", "relation": "relation"}
    parts = []
    for e in elements:
        kind, _, ident = e.partition("/")
        if kind not in kinds or not ident.isdigit():
            raise ValueError(f"not an OpenStreetMap way or relation: {e}")
        parts.append(f"{kind}({ident});")
    d = get(f"[out:json][timeout:120];({''.join(parts)});out geom;")
    out = []
    for el in d.get("elements", []):
        if el.get("type") == "way" and el.get("geometry"):
            out.append([(g["lon"], g["lat"]) for g in el["geometry"]])
        for m in el.get("members", []) if el.get("type") == "relation" else []:
            if m.get("type") == "way" and m.get("geometry"):
                out.append([(g["lon"], g["lat"]) for g in m["geometry"]])
    found = {f"{el['type']}/{el['id']}" for el in d.get("elements", [])}
    missing = set(elements) - found
    if missing:
        raise ValueError(f"OpenStreetMap has no {sorted(missing)}")
    return out


API = "https://api.openstreetmap.org/api/0.6"


def outline_api(element: str, get=None) -> list[list[tuple[float, float]]]:
    """One area's edges as `outlines` gives them, from OpenStreetMap's own
    API (`<type>/<id>/full`: the element, its ways and their nodes) rather
    than Overpass, for when Overpass is too busy: a way's line, or each of a
    relation's member ways' lines."""
    import xml.etree.ElementTree as ET

    from .http import request

    kind, _, ident = element.partition("/")
    if kind not in ("way", "relation") or not ident.isdigit():
        raise ValueError(f"not an OpenStreetMap way or relation: {element}")
    root = ET.fromstring((get or request)(f"{API}/{kind}/{ident}/full", timeout=120))
    nodes = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
    ways = {w.get("id"): [nodes[nd.get("ref")] for nd in w.iter("nd") if nd.get("ref") in nodes] for w in root.iter("way")}
    if kind == "way":
        return [ways[ident]] if ident in ways else []
    rel = next((r for r in root.iter("relation") if r.get("id") == ident), None)
    if rel is None:
        return []
    return [ways[m.get("ref")] for m in rel.iter("member") if m.get("type") == "way" and m.get("ref") in ways]
