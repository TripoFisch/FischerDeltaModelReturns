"""Record the western test before consulting its verification records."""

import os, sys, json, hashlib
from unittest.mock import patch
from pathlib import Path
import numpy as np
import seed_cloud as sc
from sherman import SCR, HERE, save


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(c):
    source = HERE.with_name("bay_montezuma_20261229") / "west-gauge-map.json"
    geo = json.loads(source.read_bytes())
    pos = []
    for s, num in [("SNC", 476), ("CYG", 474)]:
        for key in ("agency", "card"):
            x = geo[s][key]["neighbors"][0]
            if key == "agency":
                assert x["channel"] == num
            pos.append((s + "-" + key, x["channel"], x["model_m"]))
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c)
    import shutil

    transport = sc.rt.qd.run
    record = {"location": sha(source), "points": pos}
    extra = {}

    def track(*args, **kw):
        if len(args) < 6 or isinstance(args[0], (str, Path)) or not args[5]:
            return transport(*args, **kw)
        g = args[2]
        added = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
        assert all(k[0] not in ("SNC", "CYG") for k in args[5])
        ix, y, tr, b = transport(*args[:5], [*args[5], *added], *args[6:], **kw)
        assert y.shape[1] == 47 and len(y) > 1300
        extra[tag] = y[:, 43:].copy()
        return ix, y[:, :43], tr, b

    work = SCR / "extra"
    work.mkdir(exist_ok=True)
    shutil.copyfile(SCR / (c + "-weights.npz"), work / (c + "-weights.npz"))
    for tag in ("cloudzero", "inverse"):
        metrics = []
        with (
            patch.object(sc.rt.qd, "run", track),
            patch.object(sc, "SCR", work),
            patch.object(sc, "save", lambda n, d: metrics.append(d)),
        ):
            sc.run(c, tag)
        with (
            np.load(SCR / (c + "-" + tag + ".npz")) as old,
            np.load(work / (c + "-" + tag + ".npz")) as fresh,
        ):
            for k in ("t", "y"):
                np.testing.assert_array_equal(fresh[k], old[k])
            extra["t"] = fresh["t"]
        assert metrics[0]["residual"] < 1e-6
        record[tag] = metrics[0]
    out = work / (c + "-frozen.npz")
    np.savez(out, **extra)
    record["series"] = sha(out)
    save(c + "-blind-map.json", record)


if __name__ == "__main__":
    freeze(sys.argv[1])
