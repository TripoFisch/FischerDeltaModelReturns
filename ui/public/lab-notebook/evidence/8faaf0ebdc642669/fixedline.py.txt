"""Anchor the exact line in prior evidence and compare dates without reselection."""

from dataclasses import asdict
import numpy as np
from pyproj import Transformer
from field_sources import PREVIOUS, emit, sha, prior, HERE, read
from retention import context
from pixels import POSE
from edge_metrics import runs, check, supports, Edge
from measure import counts
from scipy.ndimage import label

TARGET = "2023-02-13"


def line():
    return Edge(**read(HERE / "frame.json")["edge"])


def coordinates(edge):
    u, v = POSE * edge.points()
    x, y = Transformer.from_crs(32610, 4326, always_xy=True).transform(u, v)
    return dict(
        metres=np.stack([u, v], axis=1).tolist(), geo=np.stack([x, y], axis=1).tolist()
    )


def strips(row, zones, e):
    info = {}
    for n in (1, 3, 10):
        a, b = e.paired(zones["reach"].shape, n)
        zone = zones["reach"]
        days = info[str(n * 10)] = {}
        for k, (ok, wet) in {
            **row["labels"],
            "strict": (row["agreement"], row["labels"]["green_nir"][1]),
        }.items():
            good = ok & zone
            paired = good[a] & good[b]
            first, second = wet[a][paired], wet[b][paired]
            days[k] = [
                int(paired.sum()),
                int(first.sum()),
                int(second.sum()),
                int((first & ~second).sum()),
                int((~first & second).sum()),
            ]
            assert days[k][1] - days[k][2] == days[k][3] - days[k][4]
    return info


def run():
    tests = check()
    archive = {}
    candidate = None
    y = prior("retention")["dates"]
    for d, row, p, zones in context():
        clear, wet = row["labels"]["green_nir"]
        observed = clear & zones["reach"]
        for k in ("reach", "lower"):
            assert counts(clear & zones[k], wet, p) == y[d][k + "_green_nir"]["now"]
        archive[d] = (row, zones)
        if d != TARGET:
            continue
        missed = observed & wet & ~p
        dry = observed & ~wet
        comparison = runs(missed, dry)
        whole = [asdict(e) for e in comparison if e.length == comparison[0].length]
        # The earlier 370 m finding was the longest line on the largest patch.
        ids, n = label(missed)
        largest = np.argmax(np.bincount(ids.ravel())[1:]) + 1
        focus = ids == largest
        assert n == 58 and focus.sum() == 2130
        local = runs(focus, dry)
        dominant = [e for e in local if e.length == local[0].length]
        assert dominant and dominant[0].length == 37
        ties = [asdict(e) for e in dominant]
        if len(ties) > 1:
            raise ValueError("Anchor line not unique")
        candidate = dominant[0]
        sizes = supports(missed, dry, candidate)
        assert (
            candidate in runs(clear & wet, clear & ~wet)
            or candidate.length <= runs(clear & wet, clear & ~wet)[0].length
        )
    assert len(archive) == 26 and candidate
    measures = {
        d: dict(
            stage=r["stage"], discharge=r["discharge"], bands=strips(r, z, candidate)
        )
        for d, (r, z) in archive.items()
    }
    primary = measures[TARGET]["bands"]["10"]["green_nir"]
    assert primary == [37, 37, 0, 37, 0]
    return dict(
        previous=sha(PREVIOUS / "checks.json"),
        target=TARGET,
        edge=asdict(candidate),
        ties=ties,
        whole_longest=whole,
        positions=coordinates(candidate),
        components=sizes,
        tests=tests,
        days=measures,
        columns=[
            "clear_pairs",
            "first_water",
            "second_water",
            "first_only",
            "second_only",
        ],
    )


if __name__ == "__main__":
    r = run()
    emit(r, "frame")
    for k in ("edge", "positions", "components"):
        print(k, r[k])
    for d, v in r["days"].items():
        print(
            d,
            round(v["stage"], 2),
            v["bands"]["30"]["green_nir"][:3],
            v["bands"]["30"]["strict"][:3],
        )
    print(r["days"][TARGET])
