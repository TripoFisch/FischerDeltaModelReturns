"""Compare station safeguards and conditional trajectories with verified clocks."""

import numpy as np
from catalog import TRACE, content, read
from review import compact

from collect import C37, CAL, RECENT
from match import BANDS, fetch, same


def main():
    def key(r):
        return r["case"], r["index"], r["band"]

    old = {key(r): r for r in read(C37 / "transfer.json")["rows"]}
    pairs = {key(r): r for r in read("paired.json")["rows"]}
    cases = read("archive.json")["cases"]
    seals = {k: read(k + ".json")["cases"] for k in ("agreement", "conditional")}
    out = []
    checks = 0
    for c in CAL + RECENT:
        truth = fetch(c, cases[c])
        fields = {}
        for k, d in seals.items():
            if c not in d:
                assert k == "conditional" and c in CAL
                continue
            data = dict(np.load(TRACE / (c + "-" + k + ".npz")))
            assert content(data) == d[c]["hash"]
            np.testing.assert_array_equal(data.pop("t"), truth["t"])
            assert not set(fields) & set(data)
            fields.update(data)
        for b, (start, stop) in BANDS.items():
            x = truth["y"][start:stop]
            ok = np.isfinite(x)
            n = ok.sum(0)
            rms = {}
            for label, z in fields.items():
                e = np.where(ok, z[start:stop] - x, 0.0)
                rms[label] = np.sqrt((e * e).sum(0) / np.maximum(n, 1))
            for index in np.flatnonzero(n >= 24):
                j = int(index)
                data = {
                    k: round(float(v[j]), 6)
                    for k, v in rms.items()
                    if np.isfinite(v[j])
                }
                ix = c, j, b
                prev = pairs[ix]
                assert n[j] == prev["n"]
                if ix in old:
                    assert same(data["hydro"], old[ix]["rms"]["fade"])
                    checks += 1
                for tag in ("dense", "hourly"):
                    if tag in data:
                        ref = "fade" if prev[tag] else "direct"
                        assert same(data[tag], prev["rms"][ref])
                    else:
                        assert not prev[tag]
                out.append([*ix, int(n[j]), data])
    assert checks == len(old) and len(out) == len(pairs)
    compact(
        "expanded",
        {
            "columns": ["case", "index", "band", "n", "rms"],
            "controls": checks,
            "rows": out,
        },
    )
    print("Matched", len(pairs), checks)


if __name__ == "__main__":
    main()
