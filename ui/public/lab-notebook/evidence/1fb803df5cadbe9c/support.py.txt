"""Paired sensor and gauge coverage without image inspection."""

from collections import defaultdict, Counter
from datetime import datetime
import sys, logging
from inputs import digest, emit, HERE, TRAIN, station
from dates import times
from metadata import day, catalog_version, document
from california import both, ZONES


def coefficients(root):
    def group(name):
        return [e for e in root.iter() if e.tag.split("}")[-1] == name]

    baseline = group("PROCESSING_BASELINE")[0].text
    gain = float(group("BOA_QUANTIFICATION_VALUE")[0].text)
    terms = {e.attrib["band_id"]: float(e.text) for e in group("BOA_ADD_OFFSET")}
    assert gain == 10000.0
    if terms:
        assert all(terms[k] == -1000.0 for k in ("2", "7", "11"))
        return dict(baseline=baseline, scale=gain, offset=-1000.0, documented=True)
    # Earlier products have a multiplicative conversion only. The 04.00
    # example is ambiguous. Exclude it from the primary radiometric test.
    return dict(
        baseline=baseline,
        scale=gain,
        offset=0.0 if float(baseline) < 4.0 else None,
        documented=False,
    )


def samples():
    checks = {}
    for name, example in catalog_version().items():
        body, origin = document(example, "product")
        q = coefficients(body)
        assert q["baseline"] == name
        checks[name] = dict(metadata=origin, sample=example["id"], **q)
    return checks


def cohort(d):
    return "first" if int(d[:4]) in TRAIN else "later"


def group(q):
    return "broad" if q > 500 else "low" if q < 50.0 else "moderate"


def rank(candidates, cap):
    sort = sorted(candidates, key=lambda d: (candidates[d], d))
    clear = []
    backups = []
    for date in sort:
        if date[:7] in {k[:7] for k in clear}:
            backups.append(date)
        else:
            clear.append(date)
    return (clear + backups)[:cap]


def combine():
    records, reasons = times()
    calibration = samples()
    entries = {}
    offered = defaultdict(dict)
    for d, item in records.items():
        props = item["properties"]
        key = props["s2:processing_baseline"]
        v = entries[d] = dict(
            era=cohort(d),
            source=item["id"],
            cloud=props["eo:cloud_cover"],
            baseline=key,
            start=props["datetime"],
        )
        if reasons[d]:
            v["reason"] = reasons[d]
            continue
        try:
            at, metadata = day(item)
            values, origin = station(at)
        except (FileNotFoundError, AssertionError):
            if "fetch" in sys.argv:
                raise
            v["reason"] = "unavailable station or timing record"
            continue
        base = datetime.fromisoformat(props["datetime"])
        v.update(
            time=at.isoformat(),
            granule=metadata,
            station=origin,
            delta_s=(at - base).total_seconds(),
            standard=both(at, values, ZONES["standard"]),
            seasonal=both(at, values, ZONES["seasonal"]),
            catalog=both(base, values, ZONES["standard"]),
        )
        if not v["standard"]["supported"]:
            v["reason"] = "unsupported station brackets"
            continue
        if calibration[key]["offset"] is None:
            v["reason"] = "unverified radiometric offset"
            continue
        v["class"] = group(v["standard"]["discharge"])
        offered[v["era"], v["class"]][d] = v["cloud"]
    keep = []
    for (era, label), data in sorted(offered.items()):
        keep += rank(data, 4 if label == "broad" else 8)
    for d, v in entries.items():
        if "reason" not in v and d not in keep:
            v["reason"] = "acquisition cap"
    return dict(
        origin=digest(HERE / "inventory.json"),
        examples=calibration,
        observations=entries,
        selected=sorted(keep),
    )


def summary(result):
    print(
        "omissions",
        dict(
            Counter(
                v.get("reason", "accepted") for v in result["observations"].values()
            )
        ),
    )
    for era in ("first", "later"):
        selected = {
            d: v
            for d, v in result["observations"].items()
            if not v.get("reason") and v["era"] == era
        }
        print(era, len(selected), dict(Counter(v["class"] for v in selected.values())))
        for d, v in selected.items():
            print(
                d,
                v["class"],
                v["baseline"],
                round(v["cloud"]),
                round(v["standard"]["stage"], 2),
                round(v["standard"]["discharge"], 1),
            )


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    out = combine()
    summary(out)
    emit(out, "dates")
