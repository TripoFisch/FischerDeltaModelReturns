"""Freeze forecast arrays in a process restricted to the archived predictors."""
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np
from shape_model import OPTIONS, forecasts

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "bay_tide_window_20261229"
OLD = Path(os.environ["PRIOR_MEM"])
CACHE = Path(os.environ["TW_CACHE"])
BASE = ("hold", "smooth", "lag", "mean")
DATES = ("2017-04-01", "2017-09-01", "2018-04-01", "2018-09-01",
         "2022-04-01", "2023-04-01", "2023-09-01", "aug19", "sep03", "oct03", "oct18", "nov02", "nov19")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def content(data):
    h = hashlib.sha256()
    for name, a in sorted(data.items()):
        h.update(name.encode())
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def read(path, pin):
    with np.load(path, allow_pickle=False) as f:
        obj = dict(f)
    assert content(obj) == pin
    return obj


def controls():
    checks = {}
    for file in ("point.sha256", "join.sha256"):
        for row in (PRIOR / file).read_text().splitlines():
            code, name = row.split()
            checks[name] = code
    entries = []
    for name in ("inputs.json", "earlier.json", "join.json"):
        f = PRIOR / name
        assert digest(f) == checks[name]
        entries.append(json.loads(f.read_bytes()))
    assert set(entries[0]["cases"]) == set(DATES) and len(entries[0]["stations"]) == 43
    return entries


def admit(file_list):
    admitted = {path.resolve() for path in file_list}

    def audit(event, args):
        if event == "open" and isinstance(args[0], (str, bytes)):
            p = Path(os.fsdecode(args[0])).resolve()
            if p.suffix in (".npz", ".csv", ".json", ".sqlite", ".db") and p not in admitted:
                raise PermissionError("unlisted file")

    sys.addaudithook(audit)
    for path in [PRIOR / "joined.csv", CACHE / "cards/sep03-week.npz", OLD / "proof/sep03-match.npz"]:
        try:
            with path.open("rb"):
                pass
        except PermissionError as ex:
            assert str(ex) == "unlisted file"
        else:
            raise ValueError("unapproved input accessible")


def freeze(dest, methods=OPTIONS, predict=forecasts):
    index, earlier, models = controls()
    jobs = {}
    allowed = [dest / "receipts.json"]
    for case in DATES:
        for cut in ("actual", "week"):
            key = case + "-" + cut
            r = index["cases"][case] if cut == "actual" else earlier[case]
            source = OLD / "work" / (case + "-train.npz") if cut == "actual" else CACHE / "cards" / (case + "-past.npz")
            control = CACHE / "trace" / (key + ".npz")
            target = dest / (key + ".npz")
            allowed.extend((source, control, target))
            jobs[key] = (r, source, control, target)
    admit(allowed)
    receipts = {}
    for key, (r, source, control, target) in jobs.items():
        train = read(source, r["train" if "train" in r else "sealed"])
        fixed = read(control, models[key]["hash"])
        assert train["t"][-1] == r["issue"] and np.all(np.diff(train["t"]) == 900)
        assert fixed["t"][0] == r["issue"] + 900 and np.all(np.diff(fixed["t"]) == 900)
        output = {v: fixed[v] for v in (*BASE, "t")}
        for m in methods:
            output[m] = np.full(fixed["mean"].shape, np.nan)
        for j, site in enumerate(index["stations"]):
            if site not in models[key]["meter"]:
                assert np.isnan(output["mean"][:, j]).all()
                continue
            past = train["y"][:, j]
            pred = predict(past, *(fixed[v][:, j] for v in ("mean", "lag", "guard")))
            for k, v in pred.items():
                assert np.isfinite(v).all()
                output[k][:, j] = v
        np.savez(target, **output)
        receipts[key] = dict(launch=r["issue"], hours=len(output["t"]) / 4,
                             eligible=len(models[key]["meter"]), baseline=models[key]["hash"],
                             history=content(train), locked=content(output))
    (dest / "receipts.json").write_text(json.dumps(receipts, indent=1) + "\n")
    print(len(receipts), sum(r["eligible"] for r in receipts.values()))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]))
