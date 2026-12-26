"""One region's cycle, built from its reaches (#180).

    python -m fdmr_runner.cycle MODE REGION_DIR --data DATA [--python PY] [--asked T] [--cmems PROG] [--plan]

Run by runner/schedule/cycle.sh for each region in turn, under the cycle's
lock. MODE is the kind of cycle (fdmr_runner.drivers.MODES: hourly, full,
nightly; `delta` is read as `full`). The steps, in order:

1. fetch: gauges and forecasts (nightly: channel measurements too); nightly,
   calibrate.
2. Every driven reach that runs in this kind of cycle (fdmr_runner.drivers:
   by its kind and its flow source), in the water's order ([[handoffs]]),
   each given the published output of the reach upstream that it needs. A
   driver whose file beside region.toml is missing is left out, said so.
3. Each driver's steps after every reach's: a field's exchange at the mouth
   (nightly), a network's time scales (nightly, #197), our own solver beside
   an external model, the shadow (never failing the cycle).
4. publish: the rivers, and every driven reach's latest, linked in; and the
   region's other model versions (#172), each reach a version publishes in
   <its folder>/versions/<version>/latest.
5. Where configured, preserve and score public tidal forecasts.
6. Nightly: the nightly regime (hindcast, scores, log), then each driver's
   late steps (a coastal model's own 3D fields), never failing the cycle.

The steps before publish are recorded (#55, #36: whether each worked, how
long it took, its peak memory) in DATA/store/cycle-steps-<region>.json, which
publish copies into the cycle's index.json. A step is run through
fdmr_runner.stepstat, as its own process. Exits 1 if a step that must work
did not.

With --plan, prints the steps it would run now and runs nothing.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path
from typing import Iterator

from . import drivers
from .drivers import Ctx, Step


def ctx_for(rdir: Path, data: Path, py: str, asked: int, cmems: str = "") -> Ctx:
    d = tomllib.loads((rdir / "region.toml").read_text(encoding="utf-8"))
    return Ctx(region=rdir.name, rdir=rdir, data=data, store=data / "store" / "fdmr.sqlite", py=py, asked=asked,
               cmems=cmems, reaches=d.get("reaches", []), handoffs=d.get("handoffs", []))


def reach_steps(ctx: Ctx, mode: str, clock=time.time) -> Iterator[Step]:
    """Step 2's steps, each made when the one before has run, so that what it
    finds (an upstream reach's publish) and its time budget are as they
    stand when it starts."""
    seen = set()
    for d, r in drivers.driven(ctx.rdir):
        if mode not in d.modes or (d.one_per_region and d.name in seen):
            continue
        seen.add(d.name)
        if d.config and not (ctx.rdir / d.config).exists():
            yield Step(d.step_name or r["id"], d.label, None, skip=f"no {d.config} beside region.toml")
            continue
        for prerequisite in d.before:
            step = prerequisite(ctx, r, int(clock()))
            if step is not None:
                yield step
        yield d.run(ctx, r, int(clock()))


def extra_steps(ctx: Ctx, mode: str, which: str, clock=time.time) -> Iterator[Step]:
    """Each driver's steps `after` its reach's (in drivers.AFTER's order), or
    `late` ones, made as each starts."""
    todo = [(f, r) for d, r in drivers.driven(ctx.rdir) if not (d.config and not (ctx.rdir / d.config).exists())
            for f in getattr(d, which)]
    if which == "after":
        todo.sort(key=lambda t: drivers.AFTER.index(t[0]))
    for f, r in todo:
        s = f(ctx, r, mode, int(clock()))
        if s:
            yield s


def published(ctx: Ctx) -> tuple[list[str], list[str]]:
    """publish's --with-reach and --version arguments: every driven reach's
    latest, in region.toml's order, and each version a reach publishes."""
    with_, versions, seen = [], [], set()
    for r in ctx.reaches:
        d = drivers.driver_of(r)
        if not d or (d.one_per_region and d.name in seen) or (d.config and not (ctx.rdir / d.config).exists()):
            continue
        seen.add(d.name)
        latest = d.published(ctx, r)
        if d.publish_when_held and not latest.exists():
            continue
        with_ += ["--with-reach", str(latest)]
        for v in sorted((d.folder(ctx, r) / "versions").glob("*/latest")):
            versions += ["--version", f"{v.parent.name}={v}"]
    return with_, versions


def fetch_args(mode: str) -> list[str]:
    return ["--days", "16"] + (["--no-measurements"] if mode != "nightly" else [])


class Runner:
    """Runs the steps, or with `plan` only lists them in `planned` and prints them."""

    def __init__(self, ctx: Ctx, steps_file: Path, plan: bool):
        self.ctx, self.steps_file, self.plan, self.status = ctx, steps_file, plan, 0
        self.planned: list[tuple[str, list[str] | None]] = []

    def say(self, text: str) -> None:
        print(text, flush=True)

    def step(self, s: Step) -> None:
        self.planned.append((s.name, s.command))
        if s.command is None:
            self.say(f"{s.name}: not run, {s.skip}")
            return
        self.say(f"== {self.ctx.region}: {s.label}")
        if self.plan:
            self.say("   " + " ".join(s.command))
            return
        for d in s.dirs:
            d.mkdir(parents=True, exist_ok=True)
        if s.recorded:
            code = subprocess.call([self.ctx.py, "-m", "fdmr_runner.stepstat", str(self.steps_file), s.name, "--", *s.command])
        else:
            code = subprocess.call(s.command)
        if code and s.must_work:
            self.status = 1
        elif code:
            self.say(f"{s.name}: stopped or failed; the cycle goes on")


def run(mode: str, rdir: Path, data: Path, py: str, asked: int, cmems: str = "", plan: bool = False,
        clock=time.time) -> Runner:
    """Run (or with `plan`, list) one region's cycle; the Runner's `status`
    is 1 if a step that must work did not."""
    mode = drivers.mode_of(mode)
    ctx = ctx_for(rdir, data, py, asked, cmems)
    steps = data / "store" / f"cycle-steps-{ctx.region}.json"
    tmp = steps.with_name(steps.name + ".tmp")
    r = Runner(ctx, tmp, plan)
    if not plan:
        tmp.write_text("[", encoding="utf-8")
    r.step(Step("fetch", f"fetch ({mode})", ctx.m("fdmr_runner.fetch", rdir, ctx.store, *fetch_args(mode), "--pause", 1)))
    if mode == "nightly":
        r.step(Step("calibrate", "calibrate", ctx.m("fdmr_runner.calibrate", rdir, ctx.store, data / "calibration")))
    for s in reach_steps(ctx, mode, clock):
        r.step(s)
    for s in extra_steps(ctx, mode, "after", clock):
        r.step(s)
    if not plan:
        with tmp.open("a", encoding="utf-8") as f:
            f.write("]")
        os.replace(tmp, steps)
    with_, versions = published(ctx)
    r.step(Step("publish", "publish", ctx.m("fdmr_runner.publish", rdir, ctx.store, data / "publish" / ctx.region,
                                            "--calibration", data / "calibration" / f"{ctx.region}.json", *with_, *versions),
                recorded=False))
    # Only the publicly activated snapshot is eligible. A gauge outage
    # must never prevent publication, nor delay the capture of a forecast.
    if (rdir / "tidal_scores.toml").is_file():
        r.step(Step("tidal-scores", "score published tidal forecasts",
                    ctx.m("fdmr_runner.tidal_scores", data, rdir), must_work=False, recorded=False))
    if mode == "nightly":
        r.step(Step("nightly", "nightly regime (hindcast, scores, log)", ctx.m("fdmr_runner.nightly", rdir, ctx.store, data),
                    recorded=False))
        for s in extra_steps(ctx, mode, "late", clock):
            r.step(s)
    return r


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode")
    ap.add_argument("region", type=Path)
    ap.add_argument("--data", type=Path, default=Path(os.environ.get("FDMR_DATA", "/srv/fdmr-data")))
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--asked", type=int, help="when the cycle asked for its lock (s since 1970; default now)")
    ap.add_argument("--cmems", default=os.environ.get("FDMR_CMEMS", "/home/fdmr/venv-cmems/bin/copernicusmarine"))
    ap.add_argument("--plan", action="store_true", help="print the steps and run nothing")
    a = ap.parse_args(argv)
    return run(a.mode, a.region.resolve(), a.data, a.python, a.asked or int(time.time()), a.cmems, a.plan).status


if __name__ == "__main__":
    sys.exit(main())
