"""Water-specific scores on already opened ordinary-flow scenes."""

import numpy as np
from archives import BASE, TEST, digest, emit, read
from series import training, recent
from spatial import survey
from shapes import fit_cut, cutmaps
from anchor import channels
from banks216 import majority, score
from strips import Section
from section import isotonic


def candidates():
    earlier = read(BASE / "section.json")["comparisons"]["near"]
    ref = [v["truth"] for d, v in sorted(earlier["record"].items()) if d[:4] < "2020"]
    assert len(ref) == 27
    h, b, a = np.array(ref).T
    fitted = Section.fit(h, b, a)
    assert np.array_equal(fitted.widths, earlier["section"]["width"])
    rectangular = Section.build([np.median(h - a / b)], [np.median(b)])
    stable = isotonic(h, b)

    def widths(level):
        if level < min(h) or level > max(h):
            return None
        return dict(
            rectangle=rectangular.predict(level)[0],
            monotone=float(np.interp(level, *stable)),
            fitted=fitted.predict(level)[0],
        )

    return widths


def rates(counts):
    n, wet, over, miss = counts[:4]
    assert 0 < wet < n
    return dict(
        valid=n,
        wet=wet,
        false_wet=over,
        missed=miss,
        wrong=over + miss,
        recall=(wet - miss) / wet,
        iou=(wet - miss) / (wet + over),
        balanced=0.5 * ((wet - miss) / wet + 1.0 - over / (n - wet)),
    )


def stats(scores, baseline):
    data = [rates(r) for r in scores]
    pooled = rates(np.asarray(scores).sum(axis=0).tolist())
    keys = ("recall", "iou", "balanced", "wrong")
    medians = {k: float(np.median([v[k] for v in data])) for k in keys}
    diagnostics = {}
    for label, control in baseline.items():
        compare = [rates(r) for r in control]
        gains = np.array(
            [ref["wrong"] - new["wrong"] for ref, new in zip(compare, data)]
        )
        winner = int(gains.argmax())

        def measures(x):
            return rates(np.delete(np.asarray(x), winner, axis=0).sum(axis=0).tolist())

        main = rates(np.asarray(control).sum(axis=0).tolist())
        better = lambda a, b: (
            a["wrong"] < b["wrong"]
            and a["iou"] > b["iou"]
            and a["balanced"] > b["balanced"]
        )
        accepted = better(pooled, main) and better(measures(scores), measures(control))
        diagnostics[label] = dict(
            error_gain=int(gains.sum()),
            gain_after_best=int(gains.sum() - max(gains)),
            days_better=int((gains > 0).sum()),
            days_worse=int((gains < 0).sum()),
            passed=accepted,
        )
    return dict(pooled=pooled, median=medians, versus=diagnostics)


def run():
    rows = recent(TEST, "standard")
    assert len(rows) == 25
    widths = candidates()
    terrain = survey()
    contact = fit_cut(training(), "none")
    geometry = channels()
    report = dict(
        source={k: digest(BASE / k) for k in ("verification.json", "section.json")},
        days={},
        scores={},
        excluded=[],
        columns=["valid", "wet", "false_wet", "false_dry"],
    )
    for d, r in rows.items():
        h = r["stage"]
        section = widths(h)
        if section is None or r["discharge"] <= 0.0:
            report["excluded"].append(d)
            continue
        fit = cutmaps(contact, h)
        maps = dict(
            dry=np.zeros(terrain["core"].shape, bool),
            original=majority(terrain["z"] < h),
            static=terrain["static"],
            contact=fit["shelf50_contact"],
            simple=fit["shelf0_contact"],
        )
        for dx, m in geometry.items():
            maps[f"line_{dx}"] = majority(m["line"])
            for key, b in section.items():
                wet = (m["distance"] <= b / 2.0) & ~terrain["barrier"]
                if b <= 0.0:
                    wet &= False
                assert not np.any(wet & terrain["barrier"])
                maps[f"{key}_{dx}"] = majority(wet)
        item = report["days"][d] = dict(stage=h, widths=section, results={})
        for op in ("qa", "spectral", "agreement"):
            ok, observed = r[op]
            if ok.mean() < 0.65 or (observed & ok).sum() in (0, ok.sum()):
                continue
            item["results"][op] = {
                k: score(ok, observed, mask)[:4] for k, mask in maps.items()
            }
    pairs = ("line", "rectangle", "monotone", "fitted")
    eligible = set(pairs)
    for op in ("qa", "spectral", "agreement"):
        marks = {
            k: r["results"][op] for k, r in report["days"].items() if op in r["results"]
        }
        if len(marks) < 8 or len({k[:4] for k in marks}) < 2:
            report["scores"][op] = dict(n=len(marks))
            eligible.clear()
            continue
        table = {k: [v[k] for v in marks.values()] for k in next(iter(marks.values()))}
        controls = {k: table[k] for k in ("static", "original")}
        outcomes = {k: stats(a, controls) for k, a in table.items()}
        report["scores"][op] = dict(n=len(marks), measures=outcomes)
        for arm in pairs:
            if not all(
                outcomes[f"{arm}_{dx}"]["versus"][base]["passed"]
                for dx in geometry
                for base in controls
            ):
                eligible.discard(arm)
    report["eligible"] = sorted(eligible)
    return report


if __name__ == "__main__":
    out = run()
    print(out["excluded"], out["eligible"])
    for label, value in out["scores"].items():
        print(label, value["n"])
        for arm, r in value.get("measures", {}).items():
            q = r["pooled"]
            print(
                arm,
                q["wrong"],
                q["false_wet"],
                q["missed"],
                *[round(q[k], 3) for k in ("iou", "balanced", "recall")],
            )
    emit(out, "wet")
