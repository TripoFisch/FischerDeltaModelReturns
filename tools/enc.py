"""Chart overlays from NOAA's electronic navigational charts (#108): the
charted features a region asks for, as one small GeoJSON file in its region
data, every feature credited with its chart and edition.

    python tools/enc.py REGION_DIR [--cache DIR]

Reads the region's `charts.toml`: which ENC cells (S-57), which object
classes go in which layer (and, where a layer names them, from which cells
only), and any boundary files besides (such as a marine sanctuary's). Writes REGION_DIR/charts.json:

    {"cells": [{"name", "title", "scale", "status", "edition", "update", "edition_date", "issued"}, ...],
     "layers": {"<layer id>": GeoJSON FeatureCollection, ...},
     "credits": [...]}

Each feature has `class` (the S-57 object class), `cell`, and the attributes
listed for its class, with coded values in words (`*_text`). Where cells
overlap, the larger-scale cell's features win: a smaller-scale cell's points
inside a larger-scale cell's coverage (M_COVR) are left out, and its lines
and areas are cut there, so a wreck charted on both is drawn once, from the
more detailed chart, and a lane charted in pieces meets itself.

Model-wide: any US coastal region names its own cells. NOAA ENCs are public
domain (references.toml, ref:noaa_enc); not for navigation. Needs pyogrio
(its wheels carry GDAL with the S-57 driver) and shapely (tools/requirements.txt).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tomllib
import urllib.request
import zipfile
from pathlib import Path

ENC_URL = "https://charts.noaa.gov/ENCs/{cell}.zip"
# NOAA's ENC product catalogue: every cell's title, scale, status, edition,
# update and dates. The cells' own DSID records read edition 0 through GDAL,
# so the edition credited is the catalogue's.
CATALOGUE_URL = "https://www.charts.noaa.gov/ENCs/ENCProdCat.xml"
AGENT = "fdmr-tools/0.1 (+https://github.com/TripoFisch/FischerDeltaModelReturns)"

# Coded S-57 attribute values in words (IHO S-57 Edition 3.1, Appendix A, ref:iho_s57,
# the Object Catalogue's attribute list), for the classes the map shows.
WORDS: dict[str, dict[int, str]] = {
    "CATWRK": {1: "non-dangerous wreck", 2: "dangerous wreck", 3: "distributed remains of wreck", 4: "wreck showing mast(s)", 5: "wreck showing any portion of hull or superstructure"},
    "CATOBS": {1: "snag / stump", 2: "wellhead", 3: "diffuser", 4: "crib", 5: "fish haven", 6: "foul area", 7: "foul ground", 8: "ice boom", 9: "ground tackle", 10: "boom"},
    "WATLEV": {1: "partly submerged at high water", 2: "always dry", 3: "always under water / submerged", 4: "covers and uncovers", 5: "awash", 6: "subject to inundation or flooding", 7: "floating"},
    "QUASOU": {1: "depth known", 2: "depth unknown", 3: "doubtful sounding", 4: "unreliable sounding", 5: "no bottom found at value shown", 6: "least depth known", 7: "least depth unknown, safe clearance at value shown", 8: "value reported (not surveyed)", 9: "value reported (not confirmed)", 10: "maintained depth", 11: "not regularly maintained"},
    "CATACH": {1: "unrestricted anchorage", 2: "deep water anchorage", 3: "tanker anchorage", 4: "explosives anchorage", 5: "quarantine anchorage", 6: "sea-plane anchorage", 7: "small craft anchorage", 8: "small craft mooring area", 9: "anchorage for periods up to 24 hours", 10: "anchorage for a limited period of time", 13: "dangerous cargo anchorage"},
    "CATTSS": {1: "IMO-adopted", 2: "not IMO-adopted"},
    "CATPRA": {},
    "TRAFIC": {1: "inbound", 2: "outbound", 3: "one-way", 4: "two-way"},
    "RESTRN": {1: "anchoring prohibited", 2: "anchoring restricted", 3: "fishing prohibited", 4: "fishing restricted", 5: "trawling prohibited", 6: "trawling restricted", 7: "entry prohibited", 8: "entry restricted", 9: "dredging prohibited", 10: "dredging restricted", 11: "diving prohibited", 12: "diving restricted", 13: "no wake", 14: "area to be avoided", 27: "speed restricted"},
    "CATNAV": {1: "clearing line", 2: "transit line", 3: "leading line bearing a recommended track"},
    "TECSOU": {1: "found by echo-sounder", 2: "found by side scan sonar", 3: "found by multi-beam", 4: "found by diver", 5: "found by lead-line", 6: "swept by wire-drag", 7: "found by laser", 8: "swept by vertical acoustic system", 9: "found by electromagnetic sensor", 10: "photogrammetry", 11: "satellite imagery", 12: "found by levelling", 13: "swept by side-scan sonar", 14: "computer generated"},
}
# The attributes kept, for any class (those it has).
KEEP = ["OBJNAM", "NOBJNM", "CATWRK", "CATOBS", "WATLEV", "VALSOU", "QUASOU", "TECSOU", "SORDAT", "SORIND", "CATACH", "CATTSS",
        "ORIENT", "TRAFIC", "DRVAL1", "DRVAL2", "RESTRN", "CATNAV", "INFORM", "NINFOM", "STATUS", "PEREND", "PERSTA"]
# GDAL's S-57 dataset-identification fields: edition, update, issue and update dates, compilation scale.
DSID = {"scale": "DSPM_CSCL"}


def fetch(cell: str, cache: Path) -> Path:
    """The cell's base file (.000), its updates beside it (GDAL applies them)."""
    z = cache / f"{cell}.zip"
    if not z.exists():
        cache.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(ENC_URL.format(cell=cell), headers={"User-Agent": AGENT})
        with urllib.request.urlopen(req, timeout=300) as r:
            z.write_bytes(r.read())
    d = cache / cell
    if not d.exists():
        with zipfile.ZipFile(z) as zf:
            zf.extractall(d)
    hits = sorted(d.rglob(f"{cell}.000"))
    if not hits:
        raise SystemExit(f"{cell}: no {cell}.000 in {z}")
    return hits[0]


def catalogue(cache: Path, cells: list[str]) -> dict[str, dict]:
    """The catalogue's entry for each cell: title, scale, status, edition, update,
    edition date (uadt) and issue date of the latest update (isdt)."""
    import xml.etree.ElementTree as ET

    f = cache / "ENCProdCat.xml"
    if not f.exists():
        cache.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(CATALOGUE_URL, headers={"User-Agent": AGENT})
        with urllib.request.urlopen(req, timeout=300) as r:
            f.write_bytes(r.read())
    out = {}
    want = set(cells)
    for _, el in ET.iterparse(f, events=("end",)):
        if el.tag.rsplit("}", 1)[-1] != "cell":
            continue
        get = {c.tag.rsplit("}", 1)[-1]: (c.text or "").strip() for c in el}
        if get.get("name") in want:
            out[get["name"]] = {
                "title": get.get("lname"), "scale": int(get["cscale"]) if get.get("cscale") else None,
                "status": get.get("status"), "edition": int(get["edtn"]) if get.get("edtn") else None,
                "update": int(get["updn"]) if get.get("updn") else None,
                "edition_date": get.get("uadt"), "issued": get.get("isdt"),
                "zip_datetime": get.get("zipfile_datetime_iso8601"),
            }
        el.clear()
    return out


def _value(v):
    """A GDAL field value as plain JSON (lists of codes stay lists)."""
    if v is None:
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    if hasattr(v, "tolist"):
        v = v.tolist()
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


def _codes(v) -> list[int]:
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return [int(x) for x in v if str(x).strip().lstrip("-").isdigit()]
    s = str(v).strip()
    return [int(x) for x in s.replace(";", ",").split(",") if x.strip().isdigit()] if s else []


def read_cell(path: Path, classes: set[str]) -> tuple[dict, dict[str, list], object]:
    """A cell's identification, its features of the given classes ({class: [(geometry, attributes)]}),
    and its coverage (M_COVR, CATCOV 1) as one shapely geometry."""
    import pyogrio
    from shapely import from_wkb
    from shapely.ops import unary_union

    layers = {name for name, _ in pyogrio.list_layers(path)}
    ds = pyogrio.read_dataframe(path, layer="DSID", read_geometry=False)
    ident = {k: _value(ds[f].iloc[0]) if f in ds else None for k, f in DSID.items()}
    feats: dict[str, list] = {}
    for c in sorted(classes & layers):
        meta, _, geoms, fields = pyogrio.raw.read(path, layer=c, return_fids=False)
        names = list(meta["fields"])
        for i, wkb in enumerate(geoms):
            if wkb is None:
                continue
            attrs = {n: _value(fields[j][i]) for j, n in enumerate(names) if n in KEEP}
            feats.setdefault(c, []).append((from_wkb(wkb), attrs))
    cover = None
    if "M_COVR" in layers:
        df = pyogrio.read_dataframe(path, layer="M_COVR")
        polys = [g for g, cat in zip(df.geometry, df.get("CATCOV", [1] * len(df))) if g is not None and int(cat or 1) == 1]
        cover = unary_union(polys) if polys else None
    return ident, feats, cover


def properties(cls: str, cell: str, attrs: dict) -> dict:
    p = {"class": cls, "cell": cell}
    for k, v in attrs.items():
        if v is None:
            continue
        if k in WORDS:
            codes = _codes(v)
            if codes:
                p[k] = codes if len(codes) > 1 else codes[0]
                words = [WORDS[k].get(c, str(c)) for c in codes]
                p[k + "_text"] = "; ".join(words)
            continue
        if k in ("VALSOU", "DRVAL1", "DRVAL2", "ORIENT"):
            try:
                p[k] = round(float(v), 2)
            except (TypeError, ValueError):
                pass
            continue
        p[k] = v
    return p


def _round(geom, nd: int = 5):
    import numpy as np
    import shapely

    return shapely.transform(geom, lambda c: np.round(c, nd))  # 1e-5 degrees: about 1 m


def build(region: Path, cache: Path) -> dict:
    import shapely
    from shapely.geometry import box, mapping

    with open(region / "charts.toml", "rb") as f:
        cfg = tomllib.load(f)
    clip = box(*cfg["bbox"]) if cfg.get("bbox") else None
    want = {c for layer in cfg["layers"] for c in layer["classes"]}
    cat = catalogue(cache / "enc", cfg["cells"])
    cells = []
    read = []
    for cell in cfg["cells"]:
        if cell not in cat:
            raise SystemExit(f"{cell}: not in NOAA's ENC catalogue ({CATALOGUE_URL})")
        if cat[cell]["status"] != "Active":
            print(f"WARNING {cell} is {cat[cell]['status']} in the catalogue", flush=True)
        dsid, feats, cover = read_cell(fetch(cell, cache / "enc"), want)
        ident = {"name": cell, **cat[cell], "file_scale": dsid["scale"]}
        cells.append(ident)
        read.append((ident, feats, cover))
        n = sum(len(v) for v in feats.values())
        print(f"{cell}: 1:{ident['scale']}, edition {ident['edition']} update {ident['update']} (issued {ident['issued']}), {n} features", flush=True)
    # The larger the scale (the smaller its number), the more detailed the chart: those first.
    read.sort(key=lambda r: r[0]["scale"] or 1e12)
    layers = {}
    for layer in cfg["layers"]:
        out = []
        taken = None  # coverage of the more detailed cells already read
        for ident, feats, cover in read:
            if layer.get("cells") and ident["name"] not in layer["cells"]:
                continue  # this layer is taken from the cells it names only
            for cls in layer["classes"]:
                for geom, attrs in feats.get(cls, []):
                    if clip is not None and not geom.intersects(clip):
                        continue
                    point = geom.geom_type in ("Point", "MultiPoint")
                    if taken is not None:
                        # A point inside a more detailed chart's coverage is that chart's;
                        # a line or area is cut where that chart covers, so pieces meet.
                        if point:
                            if taken.contains(geom):
                                continue
                        else:
                            geom = geom.difference(taken)
                    if clip is not None and not point:
                        geom = geom.intersection(clip)
                    if geom.is_empty or (not point and geom.length == 0 and geom.area == 0):
                        continue
                    out.append({"type": "Feature", "geometry": mapping(_round(geom)), "properties": properties(cls, ident["name"], attrs)})
            if cover is not None:
                taken = cover if taken is None else shapely.union(taken, cover)
        layers[layer["id"]] = {"type": "FeatureCollection", "features": merge(out)}
        print(f"layer {layer['id']}: {len(out)} features", flush=True)
    for extra in cfg.get("boundaries", []):
        layers[extra["id"]] = boundary(extra, cache, clip)
        print(f"layer {extra['id']}: {len(layers[extra['id']]['features'])} features", flush=True)
    return {
        "built_from": "tools/enc.py",
        "sounding_datum": cfg.get("sounding_datum", ""),
        "cells": cells,
        "layers": layers,
        "credits": cfg.get("credits", []),
        "notes": cfg.get("notes", ""),
    }


# What makes two pieces one charted object: a lane or area charted on several
# cells is cut where a more detailed cell covers (build), and is put back
# together here, so its outline has no seams where the cells meet.
SAME = ("class", "OBJNAM", "INFORM", "ORIENT", "CATTSS", "CATACH", "DRVAL1", "DRVAL2", "TRAFIC", "RESTRN", "CATOBS", "CATWRK", "VALSOU")


def merge(features: list[dict]) -> list[dict]:
    """Join the pieces of each line or area charted on more than one cell; the
    joined feature keeps the most detailed cell's attributes and names every cell."""
    from shapely.geometry import mapping, shape
    from shapely.ops import linemerge, unary_union

    groups: dict[tuple, list[dict]] = {}
    out = []
    for f in features:
        if f["geometry"]["type"] in ("Point", "MultiPoint"):
            out.append(f)
            continue
        key = (f["geometry"]["type"].replace("Multi", ""),) + tuple(json.dumps(f["properties"].get(k)) for k in SAME)
        groups.setdefault(key, []).append(f)
    for fs in groups.values():
        if len(fs) == 1:
            out.append(fs[0])
            continue
        geoms = [shape(f["geometry"]) for f in fs]
        g = unary_union(geoms)
        if g.geom_type in ("MultiLineString",):
            g = linemerge(g)
        props = dict(fs[0]["properties"])  # the first is the most detailed cell's (build reads them so)
        props["cells"] = sorted({f["properties"]["cell"] for f in fs})
        out.append({"type": "Feature", "geometry": mapping(_round(g)), "properties": props})
    return out


def boundary(extra: dict, cache: Path, clip) -> dict:
    """A boundary from a file the region names (a zipped shapefile or GeoJSON), in degrees."""
    import pyogrio
    from shapely.geometry import mapping

    url = extra["url"]
    local = cache / "boundaries" / url.rstrip("/").rsplit("/", 1)[-1]
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": AGENT})
        with urllib.request.urlopen(req, timeout=300) as r:
            local.write_bytes(r.read())
    path = f"/vsizip/{local.as_posix()}" if local.suffix.lower() == ".zip" else str(local)
    if extra.get("member"):
        path += "/" + extra["member"]
    df = pyogrio.read_dataframe(path, layer=extra.get("layer"))
    if df.crs is not None and str(df.crs).upper() not in ("EPSG:4326", "OGC:CRS84"):
        df = df.to_crs("EPSG:4326")
    feats = []
    tol = float(extra.get("simplify_deg", 0.0002))
    for _, row in df.iterrows():
        g = row.geometry
        if g is None:
            continue
        if extra.get("where"):
            k, v = next(iter(extra["where"].items()))
            if str(row.get(k)) != str(v):
                continue
        g = g.simplify(tol) if tol else g
        props = {"class": "boundary", "source": extra["credit"]}
        for k in extra.get("fields", []):
            if k in row and row[k] is not None:
                props[k] = _value(row[k])
        feats.append({"type": "Feature", "geometry": mapping(_round(g, 5)), "properties": props})
    return {"type": "FeatureCollection", "features": feats}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("--cache", help="downloaded charts and boundary files (default ~/.cache/fdmr-charts)")
    args = ap.parse_args(argv)
    region = Path(args.region)
    cache = Path(args.cache) if args.cache else Path.home() / ".cache" / "fdmr-charts"
    doc = build(region, cache)
    out = region / "charts.json"
    out.write_text(json.dumps(doc, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {out.stat().st_size / 1e3:.0f} kB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
