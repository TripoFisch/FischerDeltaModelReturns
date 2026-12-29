"""Blind locations sampled separately as the initial state is exchanged."""

from pathlib import Path
from unittest.mock import patch
from sherman import SCR, HERE, save
from meter_ec import digest
import seed_cloud as sc
import numpy as np, sys, json, os
import shutil


def run(c, tags, group="carry"):
    receipt = json.loads((HERE / (c + "-" + group + "-predictors.json")).read_bytes())
    pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    work = SCR / group
    assert (work / (c + "-weights.npz")).exists()
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c)
    transport = sc.rt.qd.run
    for tag in tags:
        key = tag.split("_")[0]
        with np.load(work / (c + "-weights.npz")) as p:
            assert digest(list(p[key])) == receipt["shapes"][key]["digest"]
        extra = []

        def track(*args, **kw):
            if len(args) < 6 or isinstance(args[0], (str, Path)) or not args[5]:
                return transport(*args, **kw)
            g = args[2]
            added = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
            assert all(k[0] not in ("SNC", "CYG") for k in args[5])
            ix, y, tr, b = transport(*args[:5], [*args[5], *added], *args[6:], **kw)
            assert y.shape[1] == 47 and len(y) > 1300
            extra.append(y[:, 43:].copy())
            return ix, y[:, :43], tr, b

        with patch.object(sc.rt.qd, "run", track), patch.object(sc, "SCR", work):
            sc.run(c, tag)
        assert len(extra) == 1 and np.isfinite(extra[0]).all()
        d = c + "-" + tag
        with np.load(work / (d + ".npz")) as p:
            if tag == "joinflat":
                with (
                    np.load(SCR / (c + "-inverse.npz")) as q,
                    np.load(SCR / "extra" / (c + "-frozen.npz")) as r,
                ):
                    np.testing.assert_array_equal(q["y"], p["y"])
                    np.testing.assert_array_equal(r["inverse"], extra[0])
            np.savez_compressed(
                SCR / (d + ".npz"), y=p["y"], t=p["t"], western=extra[0]
            )


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
