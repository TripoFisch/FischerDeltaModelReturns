"""Replay a single immutable edition into a new private tree. No links back to source."""
import argparse
from pathlib import Path
import json
import os
import shutil
from time import perf_counter

from fdmr_runner.region import load_region
from fdmr_runner.version_exchange import derive


def duplicate(src, dst):
    dst.mkdir(mode=0o700, parents=False, exist_ok=False)
    first = {}
    for p in sorted(src.rglob("*")):
        target = dst / p.relative_to(src)
        if p.is_symlink():
            raise ValueError("unexpected source link")
        if p.is_dir():
            target.mkdir()
        elif p.is_file():
            st = p.stat()
            identity = st.st_dev, st.st_ino
            if identity in first:
                os.link(first[identity], target)
            else:
                shutil.copyfile(p, target)
                first[identity] = target
        else:
            raise ValueError("not a regular source file")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for field in ("region","source","output"):
        ap.add_argument(field, type=Path)
    args = ap.parse_args()
    region = load_region(args.region)
    duplicate(args.source, args.output)
    variant = args.output / "versions/ours"
    index = json.loads((args.output/"index.json").read_bytes())
    vid = json.loads((variant/"index.json").read_bytes())
    start = perf_counter()
    derive(region, args.output, index, variant, vid, {"delta"})
    print("Seconds", round(perf_counter()-start, 2))
    tmp = variant/"scoped.tmp"
    tmp.write_text(json.dumps(vid, ensure_ascii=False, separators=(",",":"))+"\n")
    os.replace(tmp, variant/"index.json")
    print({r["id"]:r["exchange_increment"] for r in vid["reaches"] if "exchange_increment" in r})
