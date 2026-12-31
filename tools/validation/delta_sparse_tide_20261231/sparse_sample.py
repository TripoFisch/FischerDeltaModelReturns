"""Apply only a single issued forecast clock to each candidate."""

from collections import defaultdict
from contextlib import closing
from dataclasses import replace

from fdmr_runner import contest
from tidal_archive import AREA, DAY, END, ROOT, START, join
from tidal_shape import block, trailing
from width_rule import choose, identify, read_files

from sparse_wave import MODES, Fit, fit


def issued_days(days, g):
    """The dense alternative is a reference signal, never a fitting input."""
    if g is None:
        return {}
    dense = {}
    for status, data in (block(days[1]), trailing(days[1], days[2])):
        if status not in {"hourly", "trailing"}:
            continue
        for t, values in data.items():
            dense[t] = choose(values, g)[-1] - values[0]
    return dense


def forecast(ledger, *, partial=False):
    """No measurement database or competitor is used when building responses."""
    shapes, registered = read_files(ROOT)
    candidates = {}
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
            locations = defaultdict(set)
            for src, site, param, field, k, t, value in db.execute(
                """
                SELECT q.source,q.site,q.parameter,q.field,q.element,p.t,p.value
                FROM predictions p JOIN points q ON p.point=q.id
                WHERE p.cycle=? AND p.kind='live:ours' AND q.reach='delta'
                  AND q.parameter IN ('specific_conductance','salinity')
                  AND p.t>? AND p.t<=?""",
                (issue, pub, pub + 14 * DAY),
            ):
                key = (param, site, pub)
                groups[key].append((t, value))
                locations[key].add((src, field, k))
            for key, rows in groups.items():
                if key in candidates or len(locations[key]) != 1:
                    candidates[key] = (Fit("ambiguous", {}, {}), {})
                    continue
                source, _, index = next(iter(locations[key]))
                _, g = identify({index}, shapes, registered, source, key[1])
                days = defaultdict(list)
                for t, x in rows:
                    days[1 + (t - pub - 1) // DAY].append((t, x))
                dense = issued_days(days, g)
                trial = fit(
                    rows, issue, pub, g.rank if g else None, dense, partial=partial
                )
                candidates[key] = trial, dense
    return candidates


def evaluate(store, *, partial=False):
    proposed = forecast(store / "ledger" / (AREA + ".sqlite"), partial=partial)
    # The old join verifies every original station and all 14 forecast days.
    archive = join(store)
    records = defaultdict(list)
    audits = {}
    for (param, site), samples in archive.items():
        for s in samples:
            key = (param, site, s.pub)
            fitted, early = proposed[key]
            audits[key] = fitted
            base = s.errors[0]
            status = fitted.status
            if status == "eligible" and len(fitted.changes) == 52 and s.day == 14:
                status = "partial day"
            if status != "eligible":
                e = (base,) * (2 + len(MODES))
            elif s.day <= 2:
                joined = base + early.get(s.target, 0.0)
                e = (base,) + (joined,) * (1 + len(MODES))
            else:
                if s.target not in fitted.changes:
                    raise ValueError("late match not on archived six-hour clock")
                e = (
                    base,
                    base,
                    *(base + change for change in fitted.changes[s.target]),
                )
            records[param, site].append(replace(s, status=status, errors=e))
    return records, audits
