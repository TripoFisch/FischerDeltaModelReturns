"""Static flow path controls on the frozen Landsat grid."""

import json
import sys
from pathlib import Path

import numpy as np
from basis import STUDY, frame, measure, totals
from catalogue import CATALOG
from connect import front, isolated
from fetch import digest
from layers import LAYERS
from memory import order, painting
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt
from score import save


def load_layers(cache, z, trans):
    receipt = {}
    layers = {}
    coded = {}
    for name, url in {**CATALOG, **LAYERS}.items():
        p = cache / (name + ".json")
        raw = json.loads(p.read_bytes())
        assert (
            "error" not in raw
            and not raw.get("exceededTransferLimit")
            and not raw.get("properties", {}).get("exceededTransferLimit")
        )
        data = raw.get("features", [])
        receipt[name] = {"url": url, "sha256": digest(p), "records": len(data)}
        if name not in LAYERS:
            continue
        detail = []
        for r in data:
            props = {k.lower(): v for k, v in r["properties"].items()}
            code = str(props.get("attribute", props.get("ftype")))
            geom = transform_geom("EPSG:4326", "EPSG:32610", r["geometry"])
            mask = rasterize(
                [(geom, 1)],
                out_shape=z.shape,
                transform=trans,
                all_touched=True,
                dtype="uint8",
            ).astype(bool)
            if name != "flow":
                assert "Polygon" in geom["type"]
            else:
                assert "LineString" in geom["type"]
            detail.append(
                {
                    "feature": props["objectid"],
                    "code": code,
                    "ftype": props.get("wetland_type"),
                    "date_ms": props.get("fdate"),
                    "name": props.get("gnis_name"),
                    "pixels": int(mask.sum()),
                }
            )

            def add(label, m=mask):
                layers.setdefault(label, np.zeros_like(m))
                layers[label] |= m

            add(name)
            coded.setdefault(name + "-" + code, np.zeros_like(mask))
            coded[name + "-" + code] |= mask
            if name == "flow" and code in ("336", "460"):
                add("channel")
            if name == "wetlands":
                if props["wetland_type"] in ("Riverine", "Freshwater Pond"):
                    add("surface")
                else:
                    add("marsh")
        receipt[name]["features"] = detail
    for key in ("area", "flow", "water", "wetlands", "channel", "marsh", "surface"):
        layers.setdefault(key, np.zeros_like(z, dtype=bool))
    layers["polygon"] = layers["area"] | layers["water"]
    layers["joint"] = layers["channel"] | layers["polygon"] | layers["surface"]
    return layers, coded, receipt


def shift(mask, delta):
    # No edge wrapping.
    out = np.zeros_like(mask)
    if delta > 0:
        out[:, delta:] = mask[:, :-delta]
    elif delta < 0:
        out[:, :delta] = mask[:, -delta:]
    else:
        out[:] = mask
    return out


def nearby(mask, n):
    if not mask.any():
        return mask
    return distance_transform_edt(~mask) <= n


def simulate(source, target, cache, out):
    base, z, obs, folders, tr = frame(source, target)
    layers, coded, receipt = load_layers(cache, z, tr)
    save(
        out,
        "sources.json",
        {
            "map": receipt,
            "pixels": {k: int(v.sum()) for k, v in {**coded, **layers}.items()},
        },
    )
    candidates = {k: v for k, v in layers.items() if v.any()}
    for tag in ("channel", "polygon", "joint"):
        candidates[tag + "-wide"] = nearby(layers[tag], 1)
        candidates[tag + "-east"] = shift(layers[tag], 10)
        candidates[tag + "-west"] = shift(layers[tag], -10)
    candidates["north"] = np.zeros_like(z, bool)
    layouts = {
        y: {
            **{k: front(z, f, "north", v) for k, v in candidates.items()},
            "free": order(-f, z),
        }
        for y, f in folders.items()
    }
    old = json.loads((STUDY / "pools.json").read_bytes())
    results = {}
    support = {}
    for day, r in base["65"].items():
        fields = {
            k: painting(ordering, r["fractions"]["q0"])
            for k, ordering in layouts[day[:4]].items()
        }
        seen = obs[day]
        counts = {k: measure(a, seen) for k, a in fields.items()}
        counts["pools"] = {
            k: v[:2] for k, v in old["dates"][day]["gauged-pools"].items()
        }
        assert all(
            counts["north"][k] == v[:2]
            for k, v in old["dates"][day]["gauged-control"].items()
        )
        assert counts["free"]["all"] == r["groups"]["all"]["counts"]["q0-history"]
        results[day] = counts
        remote = isolated(fields["free"])
        good = seen["ok"]
        truth = seen["flag"]
        for key, b in {**layers, **coded}.items():
            for n in (0, 2):
                mask = nearby(b, n)
                inside = mask & good
                outside = ~mask & good
                row = [
                    int(x.sum())
                    for x in (
                        inside,
                        inside & truth,
                        inside & remote,
                        inside & remote & truth,
                        outside,
                        outside & truth,
                        outside & remote,
                        outside & remote & truth,
                    )
                ]
                assert sum(row[::4]) == r["groups"]["all"]["n"]
                support.setdefault(str(30 * n), {}).setdefault(key, {})[day] = row
    pooled = {
        n: {k: np.sum(list(rows.values()), axis=0).tolist() for k, rows in v.items()}
        for n, v in support.items()
    }
    save(out, "overlap.json", {"pooled": pooled, "dates": support})
    save(out, "entrances.json", {"metrics": totals(base, results), "dates": results})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    simulate(*map(Path, sys.argv[1:]))
