"""Compact offline matched-error evidence plus an optional private recheck bundle."""

import re
import tarfile
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np
from zeedata import CALENDAR, calendar

import validation
from collect import LAB
from harness import BOUT, ROOT, TARGETS, development, save
from qualification import read
from trials import CASES_DEV

MASKS = ("paired", "both_00")
PRIMARY_LABELS = {
    "axis": ["whole_geometry", "deepest_geometry", "topology_geometry"],
    "braid": ["braid0full_current", "braid0full_geometry", "braid0full_effective"],
    "braidwet": [
        "braid4finite_geometry",
        "braid4finite_effective",
        "braid6finite_geometry",
    ],
    "linewet": ["line4finite_effective"],
    "fork": ["fork0full_geometry"],
    "line": ["line0full_geometry"],
    "bisect": ["braid0full_geometry", "braid0full_effective"],
    "notice": [
        "original_current_stage",
        "original_current_alert",
        "braid_effective_stage",
        "braid_effective_alert",
        "braid_effective_target",
        "braid_effective_rate",
    ],
    "coast": ["coast_geometry", "coast_current", "coast_effective"],
    "plane": ["plane_effective"],
    "depth": ["depth_geometry"],
}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def index(report):
    for scores in sorted(Path().glob("*.json")):
        name = scores.stem
        match = re.fullmatch(r"(\w+)-(continuous|ordinary|pia)-(300|150)", name)
        if match:
            group, period, tick = match.groups()
        elif name in ("notice-300", "notice-150"):
            group, tick = name.split("-")
            period = "pia"
        else:
            continue
        for label, row in read(name).items():
            if group.startswith("tight") or group in ("coast", "depth"):
                gate = label.rsplit("_", 1)[1]
                stem = f"{'tight' if group.startswith('tight') else group}-{period}-{tick}-{gate}-{label.split('_')[0]}"
            else:
                stem = f"{name}-{label}"
            yield group, period, int(tick), stem, name, label, row
    for season, test in report["periods"].items():
        if "failure" in test:
            continue
        name = "validation-" + season
        for tick, rows in read(name).items():
            for label in ("current", "candidate", "exterior"):
                yield (
                    "validation",
                    season,
                    int(tick),
                    f"{name}-{tick}-{label}",
                    name,
                    label,
                    rows[label],
                )


def terms(record, site, station, series, traces, carrier=False):
    _, score, end = calendar(record["period"])
    y, obs, good = series[site]
    b, o, ok = series[BOUT]
    clock = np.intersect1d(np.arange(score, end + 1, 600), np.intersect1d(y, b))
    im = np.searchsorted(y, clock)
    ib = np.searchsorted(b, clock)
    if carrier:
        pred = o[ib]
    else:
        t = traces["times"]
        idx = np.searchsorted(t, clock)
        assert np.array_equal(t[idx], clock)
        pred = traces["interior"][station, idx]
    diff = pred - obs[im]
    masks = [np.ones(len(clock), bool), good[im] & ok[ib]]
    # One disjoint day per coordinate, with the final end included once.
    days = max(1, (end - score + 86399) // 86400)
    assert days <= 14
    k = np.minimum(days - 1, (clock - score) // 86400)
    assert np.all((k >= 0) & (k < 14))
    result = np.zeros((2, 14, 4))
    for h, mask in enumerate(masks):
        v = diff[mask]
        j = k[mask]
        for ix, x in enumerate((np.ones_like(v), v, abs(v), v * v)):
            result[h, :, ix] = np.bincount(j, weights=x, minlength=14)
    return result


def score(report, series):
    cube = []
    meta = []
    failed = []
    traces = {}
    included = []
    for group, p, step, stem, filename, label, row in index(report):
        if "failure" in row:
            failed.append(
                {"report": filename, "label": label, "failure": row["failure"]}
            )
            continue
        target = ROOT / "research" / f"{stem}.npz"
        carrier = group == "validation" and label == "exterior"
        source = None if carrier else dict(np.load(target))
        if source is not None:
            traces[target.name] = digest(target)
            if group == "validation" or (
                step == 300
                and p != "ordinary"
                and label in PRIMARY_LABELS.get(group, [])
            ):
                included.append(target)
        info = {
            "report": filename,
            "label": label,
            "period": p,
            "step": step,
            "trace": None if carrier else target.name,
        }
        sample = np.stack(
            [
                terms(info, s, k, series[p], source, carrier)
                for k, s in enumerate(TARGETS)
            ]
        )
        cube.append(sample)
        meta.append(info)
    output = np.stack(cube)
    np.savez_compressed("paired-sums.npz", terms=output)
    save(
        "pairing",
        {
            "series": meta,
            "failures": failed,
            "masks": MASKS,
            "stations": TARGETS,
            "terms": ["n", "error_m", "absolute_error_m", "squared_error_m2"],
            "shape": ["run", "site", "mask", "day from score start", "term"],
            "sums_sha256": digest("paired-sums.npz"),
            "axis_order": list(output.shape),
        },
    )
    save("trace-identities", traces)
    return included


def pack(files):
    assert ROOT.resolve().name == "zeeland"
    target = ROOT / "research-archive.tar.gz"
    assert not target.exists()
    content = []
    with tarfile.open(target, "w:gz", compresslevel=6) as archive:
        for path in sorted(files):
            assert path.is_file() and not path.is_symlink()
            relative = path.resolve().relative_to(ROOT.resolve()).as_posix()
            assert relative.startswith(("lab/", "research/"))
            archive.add(path, arcname=relative, recursive=False)
            content.append(
                {"name": relative, "sha256": digest(path), "size": path.stat().st_size}
            )
    save(
        "bundle",
        {
            "filename": "zeeland-research-archive.tar.gz",
            "sha256": digest(target),
            "bytes": target.stat().st_size,
            "files": content,
        },
    )
    print("bundle", target.stat().st_size, digest(target))


if __name__ == "__main__":
    report = read("validation-summary")
    histories = {p: development(p) for p in CASES_DEV}
    extra = {}
    for tag, test in report["periods"].items():
        if "failure" not in test:
            histories[tag] = validation.load(tag)[0]
            extra[tag] = tuple(test["calendar"])
    with patch.dict(CALENDAR, extra):
        files = score(report, histories)
    pack([*files, *LAB.glob("grid/*.*"), *LAB.glob("reserved/*.json")])
