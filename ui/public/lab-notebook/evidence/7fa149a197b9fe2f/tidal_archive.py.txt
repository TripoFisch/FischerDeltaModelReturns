"""Precompute station alternatives before joining to the paired archive."""

import hashlib
import json
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

from delta_halfday_20261231 import halfday, publish_halfday
from fdmr_runner import contest

from tidal_shape import TRIALS, block, trailing

ROOT = Path(halfday.__file__).resolve().parent.parent
DAY = 86400
END = 1798675200
START = END - 30 * DAY
SEAL = "c95855eee11a8c7520116fc102ae6be0684f93a2c5ed68669d2cbb7a467efe7e"
AREA = "sf-bay-delta"
EC = "specific_conductance"
PARAMETERS = (EC, "salinity")
MODES = ("issued", *TRIALS)


@dataclass(frozen=True)
class Sample:
    pub: int
    day: int
    target: int
    measured: int
    status: str
    errors: tuple[float, ...]
    reference: float
    held: float | None


def prepare(ledger, shortened):
    """Read only issued Sturgeon values. No data-dependent choice of operator."""
    prepared = {}
    with closing(contest._read_only(ledger)) as db:
        cycles = db.execute(
            """
            SELECT cycle,published,recorded FROM cycles
            JOIN publication_receipts USING(cycle,kind)
            WHERE kind='live:ours' AND cycle>=? AND published<=?
            ORDER BY published,cycle""",
            (START, END - 14 * DAY),
        )
        for issue, pub, recorded in cycles:
            if not (0 < recorded <= pub and issue <= pub):
                continue
            groups = defaultdict(list)
            for source, site, param, field, t, value in db.execute(
                """
                SELECT q.source,q.site,q.parameter,q.field,p.t,p.value
                FROM predictions p JOIN points q ON p.point=q.id
                WHERE p.cycle=? AND p.kind='live:ours' AND q.reach='delta'
                AND q.parameter IN ('specific_conductance','salinity')
                AND p.t>? AND p.t<=?""",
                (issue, pub, pub + 2 * DAY),
            ):
                d = 1 + (t - pub - 1) // DAY
                groups[issue, pub, d, source, site, param, field].append((t, value))
            for key, rows in groups.items():
                if shortened and key[2] == 2:
                    first_key = (*key[:2], 1, *key[3:])
                    prepared[key] = trailing(groups.get(first_key, []), rows)
                else:
                    prepared[key] = block(rows)
    return prepared


def selected(store, ledger):
    """Recreate the audited sample, including all 420 gauge-day controls."""
    control = ROOT / "delta_halfday_20261231" / "paired-12h.json"
    if hashlib.sha256(control.read_bytes()).hexdigest() != SEAL:
        raise ValueError("wrong control")
    matched = contest.prospective_matches(ledger, store / "fdmr.sqlite", END, "delta")
    # Pass the same immutable result through both the report and pair audit.
    with patch.object(contest, "prospective_matches", return_value=matched):
        report = publish_halfday.report(store, END)
    if report != json.loads(control.read_bytes()):
        raise ValueError("control report did not reproduce")
    h = halfday.loader(ROOT, END)
    data = defaultdict(list)
    h.collect(data, AREA, matched)
    rows = halfday.complete(
        {
            k: v
            for k, v in data.items()
            if k[1] == "DSM2" and k[5] in {"discharge", *PARAMETERS}
        },
        START,
        END,
    )
    assert len(rows) == 420 and sum(map(len, rows.values())) == 67679
    # Include the signed errors and observation clock in the exact row key.
    pending = Counter()
    for (day, _, _, src, site, param, field, unit), values in rows.items():
        if param in PARAMETERS:
            for issue, obs, ours, peer, pub in values:
                pending[
                    issue, pub, day, src, site, param, field, unit, obs, ours, peer
                ] += 1
    return matched, pending


def join(store, shortened=False):
    ledger = store / "ledger" / (AREA + ".sqlite")
    prepared = prepare(ledger, shortened)
    matched, pending = selected(store, ledger)
    expected = sum(pending.values())
    out = defaultdict(list)
    for key, pair in matched["live:ours"].items():
        peer = matched["live"].get(key)
        if pair is None or peer is None:
            continue
        issue, t, location, obs = key
        reach, src, site, param, field, _, unit = location
        if reach != "delta" or param not in PARAMETERS:
            continue
        pub = pair.cycle.published
        day = 1 + (t - pub - 1) // DAY
        value = pair.observation
        k = (
            issue,
            pub,
            day,
            src,
            site,
            param,
            field,
            unit,
            obs,
            pair.model - value,
            peer.model - value,
        )
        if not pending[k]:
            continue
        pending[k] -= 1
        assert peer.observation == value and peer.cycle.published == pub
        assert max(issue, pair.cycle.recorded, peer.cycle.recorded) <= pub < min(obs, t)
        assert max(obs, t) <= END and pub + 14 * DAY <= END
        if day <= 2:
            status, candidates = prepared[issue, pub, day, src, site, param, field]
        else:
            status, candidates = "late", {}
        if status in ("hourly", "trailing"):
            predictions = candidates[t]
            assert predictions[0] == pair.model
        else:
            predictions = (pair.model,) * len(MODES)
        held = (
            pair.persistence - value
            if pair.persistence is not None
            and pair.baseline_kind == "captured_before_publication"
            else None
        )
        out[param, site].append(
            Sample(
                pub,
                day,
                t,
                obs,
                status,
                tuple(p - value for p in predictions),
                peer.model - value,
                held,
            )
        )
    assert not any(pending.values())
    assert len(out) == 25 and sum(map(len, out.values())) == expected == 56418
    return out
