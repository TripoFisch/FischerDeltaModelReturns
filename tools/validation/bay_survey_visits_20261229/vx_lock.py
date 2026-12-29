"""Record the survey support and request boundaries before any further USGS data."""

import sys

from id_sources import groups

from vx_sources import (
    CACHE,
    CAP,
    END,
    HERE,
    ID,
    ROOT,
    START,
    SV,
    TRIES,
    channel_rows,
    digest,
    read,
    sites,
    write,
)

PLANS = {
    "components-plan.md": "eed262d3ea4c8e34b6823e19a2aa1c7a3c2748b4b7e0fbccd7f81fc5a0d918c8",
    "hydraulic-plan.md": "27043d49599140e9112f1a3f8b802d3cde4756421172406c26ce0578638a7b18",
    "level-plan.md": "0b1c81141b56e8fe4f894c8b2d2438dfc444226eb95b61a03f694a7d879150d2",
    "matching-plan.md": "e75f33cbbba20e0fdd0e8098ae3370c3837fd5ef7437ec6ec4054caf650e3269",
    "opposed-plan.md": "dcff2b26e1302146e06b14512ccb470d38024147a88f149eab3a88edb9929b22",
    "precision-plan.md": "542ad0b5a29c42f74c9276baf4a587dac3be99244ce3bec4a10bf1c9e60a368a",
    "record-plan.md": "3b0420fefbf2a515673a8ce5f6b39b8a1b6e6f35d6b51704c633885e4ce4cc8c",
    "reverse-plan.md": "60d2ff89b65ca1ec540d38bad7be4f291fee2dc1aa1a5dbc101edca90a5df937",
    "source-plan.md": "ef16d12dfefa5deb0e0539725406de6112d1c19c6409347e364b254b50e21b49",
}


def deps():
    files = (
        SV / "sources.json",
        SV / "chosen.json",
        SV / "sv_sources.py",
        SV / "sv_measure.py",
        ID / "sources.json",
        ID / "id_sources.py",
        ROOT / "python/fdmr_plugins/river_routing/channel.py",
        ROOT / "python/fdmr_adapters/usgs.py",
        ROOT / "python/fdmr_adapters/units.py",
        ROOT / "python/fdmr_store/__init__.py",
    )
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(files)}


def protocol():
    data = channel_rows()
    marks = groups(data, "joint")
    assert len(marks) == 2036 and len(groups(data, "visit")) == 1623
    collision = {site: [] for site in sites()["supported"]}
    for (site, _, _, t), rows in marks.items():
        if len(rows) > 1:
            collision[site].append({"second": t, "count": len(rows)})
    multi = {
        site: sorted(rows, key=lambda v: v["second"])
        for site, rows in collision.items()
        if rows
    }
    assert len(multi) == 6 and sum(map(len, multi.values())) == 21
    return {
        "hosts": sites(),
        "collisions": multi,
        "archive": read("sources", ID)["archived_inputs"],
        "dependencies": deps(),
        "window": [START, END],
        "attempts": TRIES,
        "bytes_cap": CAP,
    }


def pre():
    assert not (HERE / "pre.json").exists() and not any(CACHE.iterdir())
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    write(HERE / "pre.json", {"host_plans": PLANS, "files": files} | protocol())


def check():
    saved = read("pre")
    assert saved["host_plans"] == PLANS
    assert saved == saved | protocol()
    for name, h in saved["files"].items():
        assert digest(HERE / name) == h, name


if __name__ == "__main__":
    {"pre": pre, "check": check}[sys.argv[1]]()
