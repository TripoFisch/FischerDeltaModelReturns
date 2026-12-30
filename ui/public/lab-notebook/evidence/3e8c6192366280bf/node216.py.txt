"""Second observer for material passing through node 216 on each transport substep."""

import json
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import node
import numpy as np
from current import Passage
from margin import areas
from paths import run
from replay import DATES, digest

PORTS = ("264", "265", "268", "pool", "other")
FIELDS = (
    "in_m3",
    "out_m3",
    "in_kg",
    "out_kg",
    "to264_m3",
    "to264_kg",
    "from264_m3",
    "from264_kg",
)


class Mouth(node.Audit):
    """Apply the original mixed-node audit to the three channels and single pool opening."""

    def __init__(self, g, clock, issue):
        super().__init__(g, clock, issue)
        self.j = g.node_ids.index(216)
        self.which = self.open_nodes.index(216)
        net = g.net
        ends = {
            str(g.channel_ids[i % len(net.up)]): i
            for i in np.flatnonzero(net.end_node == self.j)
        }
        assert set(ends) == set(PORTS[:3]) and not net.is_boundary[self.j]
        assert not any(self.j in b.bank_node for b in net.basins)
        assert np.sum(net.open_node == self.j) == 1
        self.ix = [ends[s] for s in PORTS[:3]]
        self.mouth = np.zeros((len(clock), len(PORTS), len(FIELDS)))


@contextmanager
def observe(g, clock, issue, out, date):
    from fdmr_plugins.dsm2 import qual_driver as qd

    a = Mouth(g, clock, issue)
    old = qd.Transport.step
    with patch.object(qd.Transport, "step", lambda tr, w: a.run(tr, w, old)):
        yield
    a.save(out / (date + "-216.npz"))


def replay(w, root, mode):
    if mode not in ("control", "inertia"):
        raise ValueError("Unexpected case")
    dest = root / ("second-" + mode)
    dest.mkdir(exist_ok=True)
    for date in DATES:
        options = {}
        if mode == "inertia":
            peak = areas(w, date)

            def builder(*args, v=peak):
                return Passage("inertia", v, *args)

            options = {"factory": builder, "unaltered": False}
        with patch.object(node, "observe", observe):
            run(w, dest, date, [7], **options)
        for ext in ("-7.json", "-7.npz"):
            assert digest(dest / (date + ext)) == digest(root / mode / (date + ext))


def extract(data):
    a = data["mouth"]
    assert a.shape == (len(data["t"]), 5, 8) and np.isfinite(a).all()
    assert np.max(data["peaks"]) < 1e-7
    duration = len(a) * 300
    totals = a.sum(axis=0)
    result = {}
    for i, n in enumerate(PORTS):
        fields = dict(zip(FIELDS, totals[i].tolist(), strict=True))
        fields["mean_to_node_m3s"] = (fields["in_m3"] - fields["out_m3"]) / duration
        fields["net_to_node_kg"] = fields["in_kg"] - fields["out_kg"]
        result[n] = fields
    np.testing.assert_allclose(
        totals[:, 4:6].sum(axis=0), totals[0, [1, 3]], rtol=1.0e-10, atol=1.0e-7
    )
    return {
        "port": result,
        "seconds": duration,
        "max_substep_errors": data["peaks"].tolist(),
    }


def summarize(root, dest):
    out = {}
    for day in DATES:
        cases = out[day] = {}
        for mode in ("control", "inertia"):
            folder = root / ("second-" + mode)
            with np.load(folder / (day + "-216.npz")) as data:
                cases[mode] = extract(data)
            for ext in ("-7.json", "-7.npz"):
                first = digest(root / mode / (day + ext))
                if first != digest(folder / (day + ext)):
                    raise ValueError("Observation changed result")
                cases[mode][ext] = first
        for n, row in cases["control"]["port"].items():
            other = cases["inertia"]["port"][n]
            for f in FIELDS:
                if f.endswith("_m3"):
                    assert other[f] == row[f]
            print(
                day,
                n,
                *[
                    round(row[f] / scale, 3)
                    for f, scale in (
                        ("mean_to_node_m3s", 1.0),
                        ("in_kg", 1000.0),
                        ("out_kg", 1000.0),
                        ("to264_kg", 1000.0),
                        ("from264_kg", 1000.0),
                    )
                ],
                "changes t",
                round((other["to264_kg"] - row["to264_kg"]) / 1000, 3),
                round((other["from264_kg"] - row["from264_kg"]) / 1000, 3),
            )
    (dest / "node216.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if len(sys.argv) == 4:
        replay(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    else:
        summarize(*map(Path, sys.argv[1:3]))
