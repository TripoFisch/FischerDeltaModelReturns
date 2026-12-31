"""Independent supplement, only where an exact-cycle observation blocked the secondary fit."""
from pathlib import Path
import json
import os
import sys
import tempfile
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seal  # noqa: E402


def build(store, original):
    raw = (original / "forecasts.json").read_bytes()
    assert seal.sha(raw) == "6595d02f22087360dc72a0ee6f4344f34ef774170f362d69551b3be2b8daf782"
    data = json.loads(raw)
    result = {}
    with seal.closing(seal.score.contest._read_only(store / "ledger/sf-bay-delta.sqlite")) as db:
        for label, group in data.items():
            first = group["forecasts"][0]
            if "atPublication" in first:
                continue
            bay = group["reach"] == "bay"
            kind = "live" if bay else "live:ours"
            state, = db.execute(
                "SELECT b.state FROM baseline_snapshots b JOIN points p ON p.id=b.point WHERE b.kind=? "
                "AND b.cycle=? AND p.reach=? AND p.source=? AND p.site=? AND p.parameter=?",
                (kind, seal.CYCLE, group["reach"], group["source"], group["site"], group["quantity"])).fetchone()
            x, y = seal.inherit.unpack(json.loads(state), seal.PUB, seal.PUB+1,
                                       seal.score.BANDS[group["quantity"]][1])
            if not len(x) or x[-1] != seal.CYCLE:
                continue
            if bay:
                last = seal.tail.cutoff(db, seal.CYCLE)
                key = seal.score.Site("bay", group["source"], group["site"], "", group["quantity"], "gauge")
                offer = seal.score.Offer(seal.PUB, seal.CYCLE, (), [])
                anchor, values, _ = seal.tail.issued(db, key, offer, last)
            else:
                last = anchor = seal.CYCLE-seal.DAY
                values = np.zeros(26)
            targets = np.array([r["t"] for r in group["forecasts"]])
            fields = seal.inherit.corrections(x[:-1], y[:-1], seal.CYCLE, anchor, values, np.maximum(anchor, targets))
            if fields is not None:
                series = [{**r, "strictSupplement": fields[i, 2] if r["t"] > last else r["issued"]}
                          for i, r in enumerate(group["forecasts"])]
                result[label] = {**group, "forecasts": series}
    return result


def main(store, original, dest):
    data = build(store, original)
    code = seal.sha(Path(__file__).read_bytes())
    raw = seal.encoded(data)
    assert data and all("atPublication" not in r for v in data.values() for r in v["forecasts"])
    proof = dict(cycle=seal.CYCLE, published=seal.PUB, start=seal.START, stop=seal.STOP,
                 sha256=seal.sha(raw), code=code, series=sorted(data),
                 original=seal.sha((original/"forecasts.json").read_bytes()))
    if dest.exists():
        old = json.loads((dest/"receipt.json").read_bytes())
        assert seal.PUB < old.pop("sealed") < seal.START and old == proof
        assert (dest/"forecasts.json").read_bytes() == raw
    else:
        stamp = int(time.time())
        assert seal.PUB < stamp < seal.START
        os.umask(0o077)
        with tempfile.TemporaryDirectory(dir=dest.parent) as td:
            out = Path(td)/"new"
            out.mkdir()
            for name, payload in [("forecasts.json", raw), ("receipt.json", seal.encoded(dict(proof, sealed=stamp)))]:
                p = out/name
                p.write_bytes(payload)
                p.chmod(0o400)
            assert time.time() < seal.START and not dest.exists()
            out.rename(dest)
    print(len(data), proof["sha256"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
