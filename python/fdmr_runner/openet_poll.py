"""Pace the metered OpenET area requests independently of the hourly river run.

One runner, one regional store. The operator may have other users of the
same quota. Reserve the next slot before the first request so interruptions
cannot cause the next hourly cycle to repeat the batch.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Protocol
from urllib.error import HTTPError

from fdmr_adapters import openet
from fdmr_store import Store

from . import soil
from .region import Region

DAY = 86_400
BUDGET = 96  # leave headroom under the entry tier's 100 calls per month
# Avoid assuming a cause for a 404. Try older support, then return to the
# recent cutoff. Both probes consume ordinary slots and can still fail.
NEXT_LAG = {0: 7, 7: 14}


class PollRun(Protocol):
    """The host queue and accounting operations used by the collector."""

    region: Region
    store: Store
    now: float
    queues: dict[str, list[Callable[[], None]]]
    openet_status: dict

    @property
    def beside_store(self) -> Path: ...

    def ask(self, label: str, fn: Callable[[], int], host: str) -> None: ...

    def fail(self, what: str, e: Exception, kept: int | None = None, counted: bool = True) -> None: ...


def _save(path: Path, state: dict) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(state), encoding="utf-8")
    temp.replace(path)


def _sample(run: PollRun, area: dict, start: int, end: int, status: dict) -> int:
    """Record only date support and counts. HTTP failures still reach Run.ask."""
    # Keep the stored date even on failure. Neither the requested
    # cutoff nor the poll time establishes when water was measured.
    today = int(run.now) // DAY * DAY
    prior = run.store.last_value(openet.SOURCE, area["site"], openet.PARAMETER, start, today)
    status["latest_day"] = prior.t if prior else None
    try:
        n = openet.OpenEtAdapter(run.store).fetch(area, start, end, repair_gaps=True)
    except openet.NoReadings:
        status["result"] = "empty"
        raise
    except HTTPError as exc:
        status["result"] = f"http-{exc.code}"
        raise
    except Exception:
        status["result"] = "failed"
        raise
    latest = run.store.last_value(openet.SOURCE, area["site"], openet.PARAMETER, start, today)
    status.update(result="updated" if n else "unchanged", stored=n,
                  latest_day=latest.t if latest else None)
    return n


def poll(run: PollRun, samples: list[dict], days: int) -> None:
    """Run once on the OpenET host queue, under the normal cycle lock."""
    path = run.beside_store / f"{openet.SOURCE}-poll-{run.region.id}.json"
    previous = {}
    now = int(run.now)
    if path.exists():
        previous = json.loads(path.read_bytes())
        if not (isinstance(previous, dict) and type(previous.get("attempted")) is int
                and type(previous.get("next_attempt")) is int and isinstance(previous.get("samples"), dict)
                and previous["attempted"] < previous["next_attempt"]):
            raise ValueError("Invalid OpenET reservation")
        if now < previous["attempted"]:
            raise ValueError("OpenET reservation is later than this cycle")
        if now < previous["next_attempt"]:
            run.openet_status = previous
            return
    batches = BUDGET // len(samples)
    if not batches:
        raise ValueError("OpenET sampling plan exceeds monthly budget")
    spacing = ((31 + batches - 1) // batches) * DAY
    start = (now // DAY - days) * DAY
    end = (now // DAY - 1) * DAY  # never request the ongoing UTC day
    states: dict[str, dict] = {}
    for s in samples:
        site = s["site"]
        last = previous.get("samples", {}).get(site, {})
        delayed = last.get("result") in ("http-404", "empty")
        lag = NEXT_LAG.get(last.get("lag_days"), 0) if delayed else 0
        states[site] = dict(result="incomplete", lag_days=lag, through=end - lag * DAY)
    run.openet_status = dict(attempted=now, next_attempt=now + spacing, samples=states)
    _save(path, run.openet_status)
    for sample in samples:
        status = states[sample["site"]]
        run.ask(f"{openet.SOURCE} {sample['site']}",
                lambda s=sample, st=status: _sample(run, s, start, st["through"], st), openet.SOURCE)
    _save(path, run.openet_status)


def plan(run: PollRun, areas: list[dict], days: int) -> None:
    names = (run.region.soil_moisture or {}).get(openet.SOURCE, [])
    if not names:
        return
    if not openet.KEY_FILE.is_file():
        run.openet_status = {"result": "not-configured"}
        return

    def batch() -> None:
        try:
            by_name = {a["site"]: a for a in areas}
            samples = [s for name in dict.fromkeys(names) for s in soil.openet_samples(by_name[f"area:{name}"])]
            poll(run, samples, days)
        except Exception as exc:
            # An unreadable quota record must neither bypass the limit nor
            # interrupt the other sources on the fetch cycle.
            run.fail(f"{openet.SOURCE} poll", exc, counted=False)

    run.queues.setdefault(openet.SOURCE, []).append(batch)
