"""Transport the fixed width rules to later published Delta forecasts."""

from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict

from fdmr_runner import contest
from tidal_archive import AREA, DAY, END, PARAMETERS, ROOT, Sample
from tidal_shape import block, trailing

from width_rule import MODES, choose, identify, read_files

START = END - 12 * DAY
STOP = END - 2 * DAY
HALF = DAY // 2


def prepare(ledger, shapes, registered):
    """Only the originally issued forecast and survey are available here."""
    data = {}
    with closing(contest._read_only(ledger)) as db:
        cycles = db.execute(
            """
            SELECT cycle,published,recorded FROM cycles
            JOIN publication_receipts USING(cycle,kind)
            WHERE kind='live:ours' AND published>=? AND published<?
            ORDER BY published,cycle""",
            (START, STOP),
        )
        for issue, pub, recorded in cycles:
            if not (0 < recorded <= pub and issue <= pub):
                continue
            clocks = defaultdict(lambda: defaultdict(list))
            indices = defaultdict(set)
            for src, site, param, field, idx, t, value in db.execute(
                """
                SELECT q.source,q.site,q.parameter,q.field,q.element,p.t,p.value
                FROM predictions p JOIN points q ON p.point=q.id
                WHERE p.cycle=? AND p.kind='live:ours' AND q.reach='delta'
                AND q.parameter IN ('specific_conductance','salinity')
                AND p.t>? AND p.t<=?""",
                (issue, pub, pub + 2 * DAY),
            ):
                day = 1 + (t - pub - 1) // DAY
                key = (src, site, param, field)
                indices[key].add(idx)
                clocks[key][day].append((t, value))
            for key, days in clocks.items():
                src, site, _, _ = key
                reason, g = identify(indices[key], shapes, registered, src, site)
                info = {
                    "location": reason,
                    "channel": "",
                    "width": "",
                    "aspect": "",
                    "rank": "",
                    "aspect_arm": "",
                    "width_arm": "",
                }
                if g is not None:
                    info.update(asdict(g))
                for day, (status, ops) in enumerate(
                    (block(days[1]), trailing(days[1], days[2])), 1
                ):
                    estimates = {t: (v[0], choose(v, g)) for t, v in ops.items()}
                    data[issue, pub, key, day] = status, estimates, info
    return data


def common(a, b):
    """Use the same reference and publication checks as the two-week audit."""
    if a is None or b is None:
        return False

    def reference(cycle, version):
        if cycle.made.get("version") != version:
            return None
        reaches = [r for r in cycle.made.get("reaches", []) if r.get("id") == "delta"]
        if len(reaches) != 1:
            return None
        source = (reaches[0].get("flow_source") or "").split()
        current = reaches[0].get("now")
        if source and current:
            return cycle.published, current, source[-1]
        return None

    left = reference(a.cycle, "ours")
    return bool(left and left == reference(b.cycle, "dsm2"))


def select(matches):
    """Pick the first paired launch, then check that both days have readings."""
    audit = Counter()
    slots = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for key, a in matches["live:ours"].items():
        issue, t, location, obs = key
        reach, src, site, param, field, _, unit = location
        if not a or reach != "delta" or param not in PARAMETERS:
            continue
        pub = a.cycle.published
        if not START <= pub < STOP or not pub < t <= pub + 2 * DAY:
            continue
        audit["matched_sturgeon_targets"] += 1
        b = matches.get("live", {}).get(key)
        if not common(a, b):
            audit["missing_peer_or_reference"] += 1
            continue
        assert (
            a.observation == b.observation and b.cycle.issue == a.cycle.issue == issue
        )
        assert max(issue, a.cycle.recorded, b.cycle.recorded) <= pub < min(obs, t)
        assert max(obs, t) <= END and pub + 2 * DAY <= END
        day = 1 + (t - pub - 1) // DAY
        slots[(src, site, param, field, unit), pub // HALF][pub, issue][day].append(
            (a, b)
        )
    first = []
    for (location, _), offers in sorted(slots.items()):
        audit["paired_halfdays"] += 1
        audit["later_launches_not_used"] += len(offers) - 1
        pub, issue = min(offers)
        chosen = offers[pub, issue]
        if set(chosen) != {1, 2}:
            audit["missing_day"] += 1
            continue
        first.append((location, pub, issue, chosen))
    audit["complete_halfdays"] = len(first)
    return first, audit


def join(store):
    """Compute the trial first. Only the grading step sees reference values."""
    ledger = store / "ledger" / (AREA + ".sqlite")
    shapes, registered = read_files(ROOT)
    candidate = prepare(ledger, shapes, registered)
    matches = contest.prospective_matches(
        ledger, store / "fdmr.sqlite", END, "delta", window_days=13, maturity_days=2
    )
    first, audit = select(matches)
    out = defaultdict(list)
    loc = {}
    identity = {}
    for (src, site, param, field, unit), pub, issue, days in first:
        assert identity.setdefault((param, site), (src, field, unit)) == (
            src,
            field,
            unit,
        )
        for day, pairs in days.items():
            status, values, info = candidate[issue, pub, (src, site, param, field), day]
            assert loc.setdefault((param, site, pub), info) == info
            for a, b in pairs:
                if status in ("hourly", "trailing"):
                    original, estimates = values[a.target]
                    assert original == a.model == estimates[0]
                else:
                    estimates = (a.model,) * len(MODES)
                held = (
                    a.persistence - a.observation
                    if a.persistence is not None
                    and a.baseline_kind == "captured_before_publication"
                    else None
                )
                out[param, site].append(
                    Sample(
                        pub,
                        day,
                        a.target,
                        a.observed_at,
                        status,
                        tuple(p - a.observation for p in estimates),
                        b.model - a.observation,
                        held,
                    )
                )
    audit["pairs"] = sum(map(len, out.values()))
    audit["supported_sections"] = len(shapes)
    return out, loc, audit, shapes
