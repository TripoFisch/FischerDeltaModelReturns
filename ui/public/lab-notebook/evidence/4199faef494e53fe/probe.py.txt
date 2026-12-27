"""Measure the original and corrected error calculation against the same saved receipt."""

from pathlib import Path
import sys, json, math, platform

root = Path(__file__).resolve().parent.parent / "river_forcing_20261227"
run = (Path(__file__).with_name("original") / "travel.py").read_text().split('if __name__ == "__main__":')[0]
files = [json.loads((root / f).read_bytes()) for f in ("drivers.json", "newberg.json", "results.json")]


def probe():
    def diff(a, b, k=""):
        assert type(a) == type(b)
        if isinstance(a, dict):
            assert a.keys() == b.keys()
            for name in a:
                yield from diff(a[name], b[name], name)
        elif isinstance(a, list):
            for s, t in zip(a, b, strict=True):
                yield from diff(s, t, k)
        elif a != b:
            assert k in ("rmse", "range") and type(a) is float
            yield (k, a, b, abs(b - a) / math.ulp(a))

    for mode in ("original", "times", "fsum", "both"):
        source = run
        if mode in ("times", "both"):
            source = source.replace("errors[k] ** 2", "errors[k] * errors[k]").replace(
                "e[k] ** 2", "e[k] * e[k]"
            )
        if mode in ("fsum", "both"):
            source = source.replace("held + sum(changes)", "held + math.fsum(changes)")
        scope = {"__file__": str(root / "travel.py"), "__name__": "probe"}
        exec(source, scope)
        x = list(diff(scope["study"](*files[:2]), files[2]))
        if mode == "times":
            actual = dict(__file__=str(root / "travel.py"), __name__="checked")
            exec((root / "travel.py").read_text(encoding="utf8"), actual)
            assert not x and actual["study"](*files[:2]) == files[2]
        print(sys.version.split()[0], platform.system(), mode, len(x), sorted(set(x))[:5], flush=True)


probe()
