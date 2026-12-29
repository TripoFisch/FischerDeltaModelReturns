"""Only the three previous GEFS-backed records and exact hourly controls."""

import json
import sys
from pathlib import Path

from qh_source import digest
from qh_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QH = HERE.parent / "bay_riffle_hours_20261229"
YEARS = (2023, 2024, 2026)
PLANS = {
    "alias-plan.md": "b2ca9e26dad0b9a1402500d81c3290b3d34112ef16a58ee445f37473454349b4",
    "balance-plan.md": "ac71bcdb850f93da286be266b7cbbf041b3cee9fc307fe04559a4852e891a9c0",
    "boundary-plan.md": "85db85aca09087404e53c931659aee330b84eb31cc686f69914f64947488d131",
    "duration-plan.md": "3a9e4673e7b02e6e51a02ffee2f10a5bb17e5ab4bbef0ec7c6d3f64876eed2f7",
    "gaps-plan.md": "2aa67a10b8516f063049785f42efdecea6bf7b413a7e1d3d953d6dc2f34b9c84",
    "restore-plan.md": "225b0c1c070109aa925cc83a60504dc410683b35f978feff7671b0f2ff6d294b",
}


def protocol():
    d = parent()
    for name, h in read("evaluated", QH)["files"].items():
        if name.endswith(".py") or name.startswith(("hourly-", "stress-")):
            assert digest(QH / name) == h
            d["dependencies"][str((QH / name).relative_to(ROOT))] = h
    d["dependencies"][str((QH / "evaluated.json").relative_to(ROOT))] = digest(
        QH / "evaluated.json"
    )
    return d | {"host_plans": PLANS}


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **protocol(),
        },
    )


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
