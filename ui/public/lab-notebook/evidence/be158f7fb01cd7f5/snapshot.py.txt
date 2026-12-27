"""Read only the issued node inflows and named drivers in the catchment protocol."""

import base64
from contextlib import closing
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

DAY = 86400
JUNCTIONS = {
    "bosporus": {"halic-head": "eyupsultan_halic"},
    "venice-lagoon": {
        "palude-cona": "dese_altino",
        "silone-sile": "SILONE_CAPOSILE",
        "osellino-tessera": "MARZENEGO_MESTRE",
        "fusina-naviglio": "NAVIGLIO_FUSINA",
        "cuori-millecampi": "CUORI_CA_BIANCA",
    },
    "rhine-meuse": {"dalfsen-vecht": "westervoort.1", "meppel-diep": "westervoort.1"},
}
STAGES = ("BLACK_SEA_NORTH", "MARMARA_SOUTH", "LIDO_DIGA_SUD", "MALAMOCCO_DIGA_NORD", "CHIOGGIA_DIGA_SUD")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def issue(base, slug):
    import fdmr_py

    pub = (base / slug / "current").resolve(strict=True)
    index = pub / "index.json"
    info = json.loads(index.read_bytes())
    assert info["region"] == slug
    reach = next(r for r in info["reaches"] if r["id"] == "tidal")
    now = datetime.fromisoformat(reach.get("now", info["now"]))
    assert now.tzinfo is not None
    now = int(now.timestamp())
    geometry = pub / "geometry" / "tidal.json"
    junctions = [r["name"] for r in json.loads(geometry.read_bytes())["nodes"]]
    indices = {k: junctions.index(k) for k in JUNCTIONS[slug] if k in junctions}
    start = now - DAY
    end = now + 2 * DAY
    files = []
    rows = []
    for day in range(start // DAY, end // DAY + 1):
        name = datetime.fromtimestamp(day * DAY, timezone.utc).date().isoformat()
        path = pub / "tidal" / (name + ".nodes.fdf")
        if not path.exists():
            continue
        kind, _, n, _, steps, t0, dt, fields = fdmr_py.read_field_file(str(path))
        assert kind == "tidal:nodes" and n >= len(junctions) and dt > 0
        values = next(v for k, u, v in fields if k == "inflow" and u == "m3/s")
        files.append(dict(name=path.name, sha256=sha(path), first=t0, steps=steps, dt=dt))
        for i in range(steps):
            t = t0 + dt * i
            if start < t <= end:
                row = {k: values[i * n + j] for k, j in indices.items()}
                rows.append([t, {k: v if math.isfinite(v) else None for k, v in row.items()}])
    notes = [
        a
        for a in reach.get("assumptions", [])
        if any(s.lower() in str(a).lower() for s in (*JUNCTIONS[slug].values(), "catchment", "precipitation"))
    ]
    return dict(
        cycle=pub.name,
        now=now,
        sha256=sha(index),
        geometry_sha256=sha(geometry),
        missing=sorted(set(JUNCTIONS[slug]) - indices.keys()),
        notes=notes,
        files=files,
        rows=rows,
    )


def requests():
    for slug, junctions in JUNCTIONS.items():
        source = "rws" if slug == "rhine-meuse" else "ispra"
        for site in sorted(set(junctions.values())):
            for quantity in ("discharge", "precipitation"):
                yield source, site, quantity, 28
    for site in STAGES:
        yield "ispra", site, "water_level", 17


def snapshot(root):
    cutoff = int(time.time())
    issued = {k: issue(root / "publish", k) for k in JUNCTIONS}
    dbfile = root / "store" / "fdmr.sqlite"
    series = []
    with closing(sqlite3.connect(dbfile.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=1")
        db.execute("BEGIN")
        for source, site, quantity, days in requests():
            for future in (False, True):
                parameter = quantity + ("_forecast" if future else "")
                lo = cutoff - (3 * 3600 if future else days * DAY)
                hi = cutoff + (2 * DAY if future else 0)
                rows = db.execute(
                    """SELECT o.t,o.value,o.fetched_at,o.qualifier,s.unit
                FROM series s JOIN obs o ON s.id=o.series_id
                WHERE s.source=? AND s.site=? AND s.parameter=? AND
                o.t BETWEEN ? AND ? AND o.fetched_at<=? AND o.value IS NOT NULL ORDER BY o.t""",
                    (source, site, parameter, lo, hi, cutoff),
                ).fetchall()
                series.append(dict(source=source, site=site, quantity=parameter, readings=rows))
    return dict(captured=cutoff, issued=issued, drivers=series)


if __name__ == "__main__":
    raw = json.dumps(snapshot(Path(sys.argv[1])), separators=(",", ":"), allow_nan=False).encode()
    print(base64.b64encode(gzip.compress(raw, mtime=0)).decode())
