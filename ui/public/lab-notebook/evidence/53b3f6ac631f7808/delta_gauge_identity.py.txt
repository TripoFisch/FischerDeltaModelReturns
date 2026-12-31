"""Audit frozen Delta station assignments without changing historical scores."""

import csv
import gzip
import hashlib
import json
import re
import sqlite3
import threading
from datetime import UTC, datetime

import fdmr_geo
import numpy as np
from fdmr_runner import assimilation, delta, ledger, overlays
from fdmr_store import Store

EC = "specific_conductance"
TEMP = "water_temperature"
TARGETS = ("HOL", "MSL", "PPT")
REGION = "sf-bay-delta"
GRID_551 = "e3ecdc72bb56dc77e2f4a86a2d9b15aa02f24bdd49b90417dbe10fcb74f67108"
GRID_553 = "244807555b135abbde28f75175c58c4054aa0a8bfc1ead752955ff66f5d9ffa8"
SOURCE = "89ed834116883d586383ce0436fdae1fc4d277705e85fe44f5b3ad106aa8d4f3"
CARDS = "c95855eee11a8c7520116fc102ae6be0684f93a2c5ed68669d2cbb7a467efe7e"


def read(path):
    return json.loads(path.read_bytes())


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"wrong input {path.name}")


def iso(t):
    return (
        datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        if t is not None
        else ""
    )


def only(path):
    """The study requires a closed checkpoint, never a running database."""
    if any(path.with_name(path.name + x).exists() for x in ("-wal", "-journal")):
        raise ValueError("need a clean, immutable copy")
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)


class FrozenStore(Store):
    """Use the actual lookup methods without the Store constructor's writes."""

    def __init__(self, path):
        self.path = path
        self._lock = threading.RLock()
        self._db = only(path)
        self._refresh_known = False


class Available:
    """Only for a separate structural test. No data values are supplied."""

    def unit(self, *args):
        return "uS/cm"

    def last_value(self, *args):
        return True


def grid(root, expected):
    p = root / "geometry" / "delta.json"
    verify(p, expected)
    raw = read(p)
    ids = [e["id"] for e in raw["elements"]]
    if len(ids) != len(set(ids)) or len(raw["lines"]) != len(ids):
        raise ValueError("ambiguous channel sequence")
    return raw, ids


def station_meta(folder):
    """Verify captured station pages, including both coordinates."""
    verify(folder / "metadata.json", SOURCE)
    for site, record in read(folder / "metadata.json")["sites"].items():
        body = gzip.decompress((folder / (site + ".html.gz")).read_bytes())
        assert hashlib.sha256(body).hexdigest() == record["source"]["sha256"]
        coords = []
        for field in ("Longitude", "Latitude"):
            m = re.search(
                field + r"</b></td><td>([-.0-9]+)", body.decode(errors="replace")
            )
            if not m:
                raise ValueError(f"missing {field} in {site}")
            coords.append(float(m[1]))
        assert coords == record["coordinates"]
        yield site, record


def line_distances(raw, point):
    return {
        e["id"]: fdmr_geo.nearest_on_line([tuple(p) for p in line], point)[2]
        for e, line in zip(raw["elements"], raw["lines"], strict=True)
        if line
    }


def registered_distance(raw, point, c):
    """Map the official upstream hydraulic distance to the drawn polyline."""
    i = next(i for i, e in enumerate(raw["elements"]) if e["id"] == c["channel"])
    e, line = raw["elements"][i], raw["lines"][i]
    fraction = c["distance"] * 0.3048 / (e["end_m"] - e["start_m"])
    if not 0 <= fraction <= 1:
        return None
    lengths = fdmr_geo.along(line)
    xy = tuple(np.interp(fraction * lengths[-1], lengths, axis) for axis in zip(*line))
    return round(fdmr_geo.distance_m(point, xy), 2)


def anchors(meta, raw, cfg, dsm, points):
    catalog = assimilation.settings(dsm)
    assert not catalog["use"]
    registered = {
        x["site"]: (k, x)
        for k in ("stations", "held_out")
        for x in catalog[k]
        if x.get("source") == "cdec" and "channel" in x and x.get("parameter") == EC
    }
    starts = {
        x["site"]: x["channel"]
        for x in dsm["shadow"]["salt_start"]
        if x["source"] == "cdec"
    }
    extra = {x["site"]: x["channel"] for x in delta.conductance_checks(dsm, cfg)}
    listed = {
        x["site"]: x
        for x in cfg["stations"]
        if overlays.station_source(cfg, x) == "cdec"
    }
    active = {
        x["site"]: x["channel"]
        for x in points
        if x["source"] == "cdec" and x["parameter"] == EC
    }
    for site, station in sorted(meta.items()):
        point = station["coordinates"]
        distances = line_distances(raw, point)
        closest = min(distances, key=distances.get)
        group, ref = registered.get(site, ("", {}))
        ref_id = ref.get("channel")
        live = active.get(site)
        st = listed.get(site)
        pin = (st or {}).get("model_channel", {}).get("id")
        listed_xy = (
            [st["lon"], st["lat"]]
            if st
            else cfg.get("conductance_verification", {}).get(site)
        )
        yield {
            "site": site,
            "lon": point[0],
            "lat": point[1],
            "source_sha256": station["source"]["sha256"],
            "coordinates_match": None if listed_xy is None else int(listed_xy == point),
            "archive_role": group,
            "archive_channel": ref_id,
            "archive_line_m": round(distances[ref_id], 2) if ref_id else None,
            "archive_position_m": registered_distance(raw, point, ref)
            if ref_id
            else None,
            "closest": closest,
            "closest_m": round(distances[closest], 2),
            "pinned": pin,
            "salt_start": starts.get(site),
            "check_only": extra.get(site),
            "replay_ec_channel": live,
            "replay_line_m": round(distances[live], 2) if live else None,
        }


def replay(region, root, obs, tag, raw, ocfg, dsm):
    """Run the real ledger finder over all reaches, then check visible values."""
    idx = read(root / "index.json")
    entry = next(r for r in idx["reaches"] if r["id"] == "delta")
    actual = ledger.check_points(region, root, idx, obs)
    current = [p for p in actual if p["reach"] == "delta"]
    lookup = overlays.NetworkValues(root, entry, ["ec", "salinity", "temperature"])
    stations = {
        (s["source"], s["site"]): s for s in read(root / "overlays.json")["stations"]
    }
    config = {
        (overlays.station_source(ocfg, s), s["site"]): s for s in ocfg["stations"]
    }
    roles = {
        (s["source"], s["site"], s.get("parameter", "discharge")): s["channel"]
        for key in ("checks", "sediment_checks")
        for s in dsm[key]
        if "channel" in s
    }
    rows = []
    for p in current:
        key = p["source"], p["site"]
        i = p["element"]
        uid = raw["elements"][i]["id"]
        checked = None
        if p["field"] in ("flow", "ssc"):
            assert roles[*key, p["parameter"]] == uid
        elif key in config:
            s = config[key]
            assert lookup.station_channel(s)[0] == i
            st = stations[key]
            assert [st["lon"], st["lat"]] == [s["lon"], s["lat"]]
            shown = st["readings"].get(p["parameter"], {})
            if "model" in shown:
                value = lookup.at(p["field"], i, shown["t"])
                checked = int(round(value, 3) == shown["model"])
                assert checked
        rows.append(
            {
                "kind": tag,
                "source": key[0],
                "site": key[1],
                "parameter": p["parameter"],
                "field": p["field"],
                "slot": i,
                "channel": uid,
                "overlay_reproduced": checked,
            }
        )
    # Test the additional verification sites independently of feed availability.
    checks = delta.conductance_checks(dsm, ocfg)
    eligible = ledger._channel_conductance(
        checks, "delta", raw, Available(), ledger.stamp(idx["now"]), current
    )
    assert {p["site"]: raw["elements"][p["element"]]["id"] for p in eligible} == {
        p["site"]: p["channel"] for p in checks
    }
    return rows, sorted(p["site"] for p in eligible)


def write(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
