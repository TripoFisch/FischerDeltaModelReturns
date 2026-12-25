"""Repeat C142 and C145 against reference and stage-selected Manning n."""

import json
import zipfile
from unittest.mock import patch

from support import DATA, experiment, save, stamp

CACHE = DATA / "transport"


def drifter_inputs():
    CACHE.mkdir(exist_ok=True)

    def raw(k):
        return json.loads((DATA / "more" / f"drift{k}.json").read_bytes())

    # Use C94C Astoria fallback for Cape Disappointment, not installed in 2013.
    water = [
        (stamp(p["t"]) - 1500, 0.94 * float(p["v"]))
        for p in raw("9439040water_level")["data"]
        if p["v"]
    ]
    forcing = {
        "noaa-tides:9440581:water_level": water,
        "noaa:9440581:water_level": water,
    }
    for p in (DATA / "more").glob("drift????????.json"):
        a = []
        for item in json.loads(p.read_bytes())["features"]:
            v = item["properties"]
            if v["unit_of_measure"] != "ft^3/s":
                raise ValueError(p)
            if v["value"] is not None:
                a.append((stamp(v["time"][:10]), float(v["value"]) * 0.028316846592))
        forcing[f"usgs:{p.stem[5:]}:discharge"] = sorted(a)
    forcing["usace-cwms:NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV:discharge"] = forcing[
        "usgs:14105700:discharge"
    ]
    (CACHE / "columbia_may_june_2013_forcing.json").write_text(json.dumps(forcing))
    wind = [
        (stamp(p["t"]), float(p["s"]), float(p["d"]))
        for p in raw("9439040wind")["data"]
        if p["s"]
        and p["d"]
        and stamp("2013-05-23") <= stamp(p["t"]) < stamp("2013-06-10")
    ]
    (CACHE / "noaa_windvec_9439040_2013-05-23_2013-06-09.json").write_text(
        json.dumps(wind)
    )
    with zipfile.ZipFile(DATA / "mcr13_drifter_data.zip") as z:
        for f in z.namelist():
            if (
                f.startswith("drift_")
                and f.endswith(".nc")
                and "/" not in f
                and "\\" not in f
            ):
                z.extract(f, CACHE / "mcr13_drifters")


def replay(base, fn, n, limited=None):
    drive = base.open_network.drive

    def forced(*args, **kwargs):
        d = drive(*args, **dict(kwargs, manning=n))
        if limited:
            for name in limited:
                i = d.net.channel_ids.index(name)
                a, b, length, _, sections = d.net.channels[i]
                d.net.channels[i] = (a, b, length, 0.031, sections)
        return d

    with patch.object(base.open_network, "drive", forced):
        return fn()


def local_trial():
    from stage import compare

    ps = experiment(145)
    local = ["main-basin-north", "main-basin-central", "rich-passage", "tacoma-narrows"]
    save(
        "c145_local",
        dict(
            replay(
                ps,
                ps.run_c145c_puget_sound_skagit_split_and_fischer_1965_duwamish,
                0.025,
                local,
            ),
            earlier=compare("puget-sound", "earlier", 0.031, limited=local),
            limited=local,
        ),
    )


if __name__ == "__main__":
    local_trial()
    ps = experiment(145)
    for code, n in (("c145", 0.025), ("c145_trial", 0.031)):
        save(
            code,
            replay(
                ps, ps.run_c145c_puget_sound_skagit_split_and_fischer_1965_duwamish, n
            ),
        )
    drifter_inputs()
    c = experiment(142)
    c.CACHE_DIR = c.c108_mod.CACHE_ROOT = CACHE
    for code, n in (("c142", 0.026), ("c142_trial", 0.020)):
        save(
            code, replay(c, c.run_deep11_columbia_mouth_2d_vs_3d_drifter_comparison, n)
        )
