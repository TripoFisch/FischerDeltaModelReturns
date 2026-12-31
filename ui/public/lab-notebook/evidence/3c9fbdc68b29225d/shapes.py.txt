"""Lock three ensemble selection rules before viewing any measured flow."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np
from pairs import digest
from traces import eligible, published, splice

BASE = "0df7d16d20a461075ba6960c6eb49920ae9c8f06da2d4419007cb309c18471be"
RECEIPT = "1accddfef37a0c2c7d1dc84ffcd6d8600351de4d60235df61ffe3e24182021ca"
CANDIDATES = ("same_river", "trim", "early_shape")
REACHES = (("BDBC1", "CLUC1", "WLKC1"), ("RMSC1", "YLOC1"))


def linked(point):
    return [name for chain in REACHES if point in chain for name in chain if name != point]


def select(raw, deterministic):
    """Retain all ties at the half-roster distance. No cross-file pairing."""
    n = len(deterministic)
    ref = np.array(deterministic[-49:])
    earlier = raw[n-49:n]
    distance = np.mean(((earlier-earlier[0])-(ref-ref[0])[:, None])**2, axis=0)
    return distance <= np.sort(distance)[(len(distance)-1)//2]


def cross_check(p, series, endpoints):
    """A corroborating gauge can support a rise over the same future hours.

    Windows begin on the first lead beyond the deterministic product, even
    if that is noon. This tests agreement, not instantaneous downstream travel.
    """
    raw = series[p]
    n = endpoints[p]
    result = np.zeros(len(raw)-n, bool)
    for begin in range(n, len(raw), 24):
        end = min(begin+24, len(raw))
        rise = (raw[begin:end]-raw[n-1]).mean(axis=0)
        if np.mean(rise) <= max(0., np.median(rise)) or np.quantile(rise, .9) <= 0:
            continue
        for neighbor in linked(p):
            if neighbor not in series:
                continue
            other = series[neighbor]
            right = min(end, len(other))
            if right-begin < 6 or endpoints[neighbor] > begin:
                continue
            if np.mean(other[begin:right]-other[endpoints[neighbor]-1]) > 0:
                result[begin-n:right-n] = True
                break
    return result


def candidates(row, data, ends):
    control = np.asarray(row["tracks"]["daily"])
    p = row["point"]
    if p not in data:
        return {name:control.tolist() for name in CANDIDATES}, [0, 0, 0]
    n = ends[p]
    raw = data[p]
    previous, stats = splice(control, n, raw)
    if not all(row["tracks"][k] == v for k, v in previous.items()) or stats != row["ensemble"]:
        raise ValueError("original ensemble controls did not reproduce")
    shifted = np.maximum(0., raw[n:]+(control[n-1]-raw[n-1]))
    k = shifted.shape[1]//10
    mask = cross_check(p, data, ends)
    keep = select(raw, row["cnrfc"])
    new = {
        "same_river":np.where(mask, shifted.mean(axis=1), np.median(shifted, axis=1)),
        "trim":np.sort(shifted, axis=1)[:,k:shifted.shape[1]-k].mean(axis=1),
        "early_shape":shifted[:,keep].mean(axis=1),
    }
    result = {}
    for key, y in new.items():
        out = np.r_[control[:n], np.pad(y, (0, 336-len(raw)), mode="edge")]
        assert len(out)==336 and np.array_equal(out[:n], control[:n])
        assert np.isfinite(out).all() and out.min()>=0.
        result[key] = out.tolist()
    return result, [int(mask.sum()), int(keep.sum()), raw.shape[1]]


def seal(storm, output):
    prior = storm/"sealed"
    if digest(prior/"traces.jsonl") != BASE or digest(prior/"receipt.json") != RECEIPT:
        raise ValueError("archive changed")
    sources = json.loads((prior/"receipt.json").read_bytes())["sources"]
    dates = defaultdict(list)
    for line in (prior/"traces.jsonl").read_text().splitlines():
        row = json.loads(line)
        dates[row["start"]].append(row)
    output.mkdir()
    path = output/"proposals.jsonl"
    # Include every original point during roster validation, even where the
    # earlier control could not be issued.
    roster = {r["point"] for rows in dates.values() for r in rows}
    audit = {}
    with path.open("x") as f:
        for start, rows in dates.items():
            data, ends = {}, {}
            matches = published(storm/"raw", start, roster, audit)
            for r in rows:
                point = r["point"]
                raw, reason = eligible(matches, point, start, r["end"])
                if (raw is not None) != (r["ensemble"] is not None):
                    raise ValueError("eligibility changed at " + point + " " + reason)
                if raw is not None:
                    data[point] = raw
                    ends[point] = r["end"]
            for r in rows:
                tracks, support = candidates(r, data, ends)
                r["tracks"].update(tracks)
                r["support"] = support
                f.write(json.dumps(r, allow_nan=False)+"\n")
    if audit != sources:
        raise ValueError("changed roster, timing or source digest")
    result = dict(forecasts=digest(path), previous=BASE, receipt=RECEIPT, archives=len(audit))
    (output/"receipt.json").write_text(json.dumps(result, indent=2)+"\n")
    print(result)


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:]))
