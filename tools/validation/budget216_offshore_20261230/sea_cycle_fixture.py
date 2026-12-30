"""Run a fresh disconnected synthetic river cycle, including a real publisher.

Only provider exit codes and offshore receipts are simulated here. The two
public test-region gauges receive wholly artificial quarter-hour observations.
No field archive, credentials or live process is consulted.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from contextlib import closing, redirect_stdout
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import fdmr_py
from fdmr_runner import cycle, drivers, publish, stepstat
from fdmr_store import ChannelMeasurement, Store, Value

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "regions" / "test-colorado"
NOW = 1735689600
STEP = 900
DAY = 86400
MOCK = "offline-not-a-provider"
MISSING = "Offshore forecast unavailable for this update."
GENERIC = "Some parts of this forecast may be missing or out of date."
DELAY = "Offshore update delayed. Showing offshore data from {time}."


@dataclass(frozen=True)
class Case:
    label: str
    source: str = "cmems:mock"
    config: bool = True
    service: str = "absent"
    previous: int | None = None
    wait: int = 0
    fetch: int = 0
    mode: str = "hourly"
    reach: str = "sea"

    def wants_sea(self) -> bool:
        return self.config and self.source.startswith("cmems:")


CASES = (
    Case("river", source="", config=False),
    Case("river_extra_file", source=""),
    Case("no_file", config=False),
    Case("noaa_unconfigured", source="noaa-ofs:example", mode="full"),
    Case("fetch_only", source="", fetch=1),
    Case("no_tool"),
    Case("no_tool_full", mode="full"),
    Case("no_tool_nightly", mode="nightly"),
    Case("budget_elapsed", service="success", wait=1800),
    Case("no_tool_and_fetch", fetch=1),
    Case("interrupted", service="interrupted"),
    Case("partial_zero_exit", service="partial"),
    Case("partial_directory", service="directory"),
    Case("first_success", service="success"),
    Case("fresh_held", service="interrupted", previous=3600),
    Case("aged_held", previous=11 * 3600),
    Case("stale", previous=24 * 3600),
    Case("stale_interrupted", previous=24 * 3600, service="interrupted"),
    Case("refresh", previous=24 * 3600, service="success"),
    Case("custom_key", reach="shelf"),
)


def seed(base: Path, case: Case):
    region = base / FIXTURE.name
    region.mkdir()
    for name in ("region.toml", "river.json"):
        shutil.copyfile(FIXTURE / name, region / name)
    if case.source:
        with (region / "region.toml").open("a", encoding="utf-8") as f:
            f.write(
                f'\n[[reaches]]\nid="{case.reach}"\nname="Synthetic coast"\nkind="coastal-field"\nflow_source="{case.source}"\n'
            )
    if case.config:
        (region / "sea.toml").write_text("refresh_h = 10\n", encoding="utf-8")
    data = base / "data"
    (data / "store").mkdir(parents=True)
    with closing(Store(data / "store" / "fdmr.sqlite")) as db:
        for site, q in (("09380000", 350.0), ("09402500", 380.0)):
            row = [
                Value(t, q * (1 + 0.2 * math.sin(2 * math.pi * (t % DAY) / DAY)))
                for t in range(NOW - 4 * DAY, NOW + 1, STEP)
            ]
            db.put_values("usgs", site, "discharge", "m3/s", row)
            measurements = [
                ChannelMeasurement(
                    NOW - (365 - i) * DAY, f, 20 * f**0.6, 8 * f**0.3, f / (20 * f**0.6)
                )
                for i, f in enumerate(range(100, 1300, 100))
            ]
            db.put_channel_measurements("usgs", site, measurements)
    return region, data


def receipt(folder: Path, age: int, key: str):
    """Small metadata fixture only. There is no ocean data in this fixture."""
    folder.mkdir(parents=True, exist_ok=True)
    fragment = {
        "kind": "coastal-field",
        "id": key,
        "dims": 2,
        "now": publish.utc(NOW - age),
        "sea_checked": NOW - age,
    }
    (folder / "reach.json").write_text(json.dumps(fragment), encoding="utf-8")


def river_digest(root, index):
    fields = sha256()
    for day in index["time"]["days"]:
        part = root / "river" / f"{day}.fdf"
        key, _, _, _, rows, _, _, arrays = fdmr_py.read_field_file(str(part))
        if (
            key != "river"
            or rows < 1
            or not any(a[0] == "flow" and min(a[2]) > 0 for a in arrays)
        ):
            raise ValueError("Missing synthetic freshwater flow")
        fields.update(part.read_bytes())
    return fields.hexdigest()


def simulate(base: Path, case: Case, producer):
    region, data = seed(base, case)
    service = base / MOCK
    if case.service != "absent":
        service.touch()
    ctx = cycle.ctx_for(region, data, MOCK, NOW)
    folder = drivers.DRIVER["cmems-sea"].published(ctx, {"id": case.reach})
    if case.previous is not None:
        receipt(folder, case.previous, case.reach)
    status = []

    def provider(cmd):
        if cmd[:3] == [MOCK, "-m", "fdmr_runner.fetch"]:
            return case.fetch
        if cmd[:3] == [MOCK, "-m", "fdmr_runner.calibrate"]:
            return 0
        if cmd[0] != "timeout" or cmd[2:5] != [MOCK, "-m", "fdmr_runner.sea"]:
            raise ValueError("Unexpected provider")
        if case.service == "success":
            receipt(folder, 0, case.reach)
        elif case.service == "directory":
            folder.mkdir(parents=True)
        elif case.service in {"partial", "interrupted"}:
            (folder.parent / "staged-field.tmp").write_bytes(b"synthetic component")
        else:
            raise ValueError("Unexpected toolbox run")
        return 124 if case.service == "interrupted" else 0

    def dispatch(cmd):
        if cmd[:3] == [MOCK, "-m", "fdmr_runner.stepstat"]:
            status.append(cmd[4])
            return stepstat.main(cmd[3:])
        if cmd[:3] == [MOCK, "-m", "fdmr_runner.publish"]:
            # Shorten the synthetic river window only.
            return producer.main([*cmd[3:], "--days", "2", "--ahead", "2"])
        if cmd[:3] == [MOCK, "-m", "fdmr_runner.nightly"]:
            return 0
        raise ValueError("Unexpected process")

    with (
        patch.object(cycle, "subprocess", SimpleNamespace(call=dispatch)),
        patch.object(stepstat, "subprocess", SimpleNamespace(call=provider)),
        patch.object(producer, "time", SimpleNamespace(time=lambda: NOW)),
        patch.object(producer, "model_version", lambda *_: {"code": "fixture"}),
        redirect_stdout(StringIO()),
    ):
        runner = cycle.run(
            case.mode,
            region,
            data,
            MOCK,
            NOW,
            str(service),
            clock=lambda: NOW + case.wait,
        )
    current = data / "publish" / region.name / "current"
    index = json.loads((current / "index.json").read_bytes())
    if [s["step"] for s in index["cycle_steps"]] != status:
        raise ValueError("Step ledger disagreement")
    reaches = [{"id": r["id"], "now": r.get("now")} for r in index["reaches"]]
    problems = index.get("problems", [])
    leaked = str(base) in json.dumps(problems) or MOCK in json.dumps(problems)
    # Never save an absolute name from the original producer's diagnostics.
    public = {
        "reaches": reaches,
        "status": index["status"],
        "problems": [
            {"step": p["step"] if str(base) not in p["step"] else "linked reach [path]"}
            for p in problems
        ],
    }
    stats = {
        "steps": [[s["step"], s["ok"]] for s in index["cycle_steps"]],
        "runner_status": runner.status,
        "river": river_digest(current, index),
        "unsafe_problem": leaked,
    }
    return public, stats


def ui(records):
    # Run the unmodified TypeScript status consumer from local source.
    script = """
    import {forecastStatus} from "./ui/src/ui/forecastStatus.ts";
    import {readFileSync} from "node:fs";
    const rows=JSON.parse(readFileSync(0,"utf8"));
    process.stdout.write(JSON.stringify(rows.map(row=>forecastStatus(row))));
    """
    result = subprocess.run(
        ["node", "--experimental-strip-types", "--input-type=module", "-e", script],
        input=json.dumps(records),
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=True,
        timeout=30,
    )
    return json.loads(result.stdout)


def run(cases, producer):
    data = {}
    with TemporaryDirectory() as td:
        for case in cases:
            base = Path(td) / case.label
            base.mkdir()
            index, stats = simulate(base, case, producer)
            data[case.label] = dict(**index, **stats)
    views = ui(list(data.values()))
    for item, message in zip(data.values(), views, strict=True):
        item["message"] = message
    return data
