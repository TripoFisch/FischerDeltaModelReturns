"""Read only the public, frozen Discovery Bay summaries listed in sources.json."""
import hashlib
import json
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = Path(os.environ.get("DISCOVERY_RECORDS", HERE.parent / "bay_montezuma_20261229"))
DIGEST = json.loads((HERE / "sources.json").read_bytes())
CASES = "aug19 sep03 oct03 oct18 nov02 nov19".split()
MODELS = ("base", "rline", "branchdrytotal", "branchmobiletotal")
BANDS = ("whole", "five", "week2")
SITES = ("DBI", "DBD", "DBI_minus_DBD")
OMEGA = 2. * np.pi / (12.4206012 * 3600.)


def read(key):
    name = key + ".json"
    raw = (PRIOR / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST[name]
    return json.loads(raw)


def save(name, value):
    def scalar(v):
        if isinstance(v, np.generic):
            return v.item()
        if isinstance(v, np.ndarray):
            return v.tolist()
        raise TypeError(type(v))
    data = json.dumps(value, ensure_ascii=False, allow_nan=False, default=scalar,
                      separators=(",", ":")) + "\n"
    assert len(data.encode()) < 6_900_000
    (HERE / (name + ".json")).write_text(data, encoding="utf8", newline="\n")


def inlet_tables():
    tables = {}
    for tag in ("complete", "inertia-full"):
        prefix = "discovery-" + tag
        index = read(prefix + "-screen")
        for k in ("gauges", "coverage"):
            assert index[k] == DIGEST[prefix + "-" + k + ".json"]
        tables[tag] = read(prefix + "-gauges")
    primary = tables["complete"]
    extra = tables["inertia-full"]
    assert primary["method"] == extra["method"]
    for c in CASES:
        for support in primary["method"]:
            for site in SITES:
                for band in BANDS:
                    def data(table):
                        return table["observations"][c][support][site][band]
                    p, q = data(primary), data(extra)
                    assert p["n"] == q["n"] >= 400
                    assert p["by_arm"]["base"] == q["by_arm"]["base"]
                    p["by_arm"]["rline"] = q["by_arm"]["rline"]
    return primary["method"], primary["observations"]


def sections(trace, level, spacing=2., nearest=False):
    """Use supported sections only. End extensions and gaps are not soundings."""
    row = read("node-197-geometry")["traces"]["east"]["trials"][trace]
    level_data = row["levels"][str(float(level))]
    good = [(s, body[0], body[1]) for s, (body, label) in
            zip(row["offsets_m"], level_data["cross"], strict=True)
            if body and label == "supported" and min(body[:2]) > 0.]
    L = row["length"]
    proof = dict(length=L, supported=len(good), total=len(row["offsets_m"]),
                 level=level, trace=trace, nearest=nearest, spacing=spacing)
    if len(good) < 5:
        return None, proof
    chain, width, area = np.asarray(good).T
    edges = np.linspace(0., L, int(np.ceil(L/spacing))+1)
    mid = .5*(edges[1:]+edges[:-1])
    if nearest:
        ids = np.argmin(abs(mid[:, None] - chain[None, :]), axis=1)
        B, A = width[ids], area[ids]
    else:
        B, A = np.interp(mid, chain, width), np.interp(mid, chain, area)
    R = A/(B + 2.*A/B)
    station = read("discovery-gauge-support")["sites"]["DBI"]
    point = station["east_chainage"]
    assert 50. < point < L-50.
    proof.update(first=chain[0], last=chain[-1], max_gap=np.diff(chain).max(),
                 exterior_extension=chain[0], interior_extension=L-chain[-1],
                 lateral_offset=station["east_axis_m"], chainage=point,
                 depth_min=np.min(A/B), area_min=A.min(), area_max=A.max())
    return (edges, B, A, R, point), proof


def surveys(include_nearest=True):
    for trace in ("center", "west", "east", "north", "south"):
        for h in (.5, 1., 1.5):
            yield trace+"-"+str(h), sections(trace, h)
    yield "fine", sections("center", 1., 1.)
    if include_nearest:
        yield "nearest", sections("center", 1., nearest=True)
