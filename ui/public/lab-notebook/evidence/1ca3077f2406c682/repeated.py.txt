"""Test if repeated river columns carry identical raw tokens for every timestamp."""
import csv
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from fdmr_adapters import cnrfc
from pairs import digest, series
import seasons

PREVIOUS = "ccc18976f97340911fdb3f92a8bf89ebffd89235aeaa072c736eef8ea325bf2c"


def identical(raw, tag, group, names, results):
    original = series(raw, tag, group, names)
    with ZipFile(io.BytesIO(raw)) as archive:
        member = f"{tag}_{group}_csv_export.csv"
        if archive.namelist() != [member]:
            raise ValueError("unexpected archive")
        head, kinds, *records = csv.reader(io.StringIO(archive.read(member).decode("utf-8", "strict")))
    for point in names:
        indices = [i for i, key in enumerate(zip(head, kinds)) if key == (point, "QINE")]
        if len(indices) < 2:
            continue
        assert point not in original
        lines = [s for s in records if s and s[0].strip()]
        conflict = sum(len(s) <= indices[-1] or len({s[i] for i in indices}) != 1 for s in lines)
        counts = dict(issue=tag, group=group, point=point, columns=len(indices),
                      times=len(lines), conflicts=conflict, accepted=False)
        results.append(counts)
        if conflict or not lines:
            continue
        issue, parsed = cnrfc.parse(raw, [point])
        assert tag == issue and list(parsed) == [point]
        times = [r.t for r in parsed[point]]
        flows = [r.value for r in parsed[point]]
        if not times or times != sorted(set(times)) or not np.isfinite(flows).all():
            continue
        if not all(t % 3600 == 0 for t in times):
            continue
        original[point] = times, flows
        counts["accepted"] = True
    return original


def repeat(snapshot, pairing, folder, previous, output):
    old = previous/"forecasts.jsonl"
    assert digest(old) == PREVIOUS
    rows = [json.loads(line) for line in old.read_text().splitlines()]
    archive = json.loads((previous/"receipt.json").read_bytes())
    survey = []
    # Scope the alternate loader to this isolated historical replay. All other
    # issue, observation and horizon rules come from the original study.
    assert seasons.series is series
    def audited(*args):
        return identical(*args, survey)
    try:
        seasons.series = audited
        seasons.prepare(snapshot, pairing, folder, output)
    finally:
        seasons.series = series
    assert json.loads((output/"receipt.json").read_bytes())["files"] == archive["files"]
    current = [json.loads(line) for line in (output/"forecasts.jsonl").read_text().splitlines()]
    retained, extended = 0, 0
    assert len(current) == len(rows)
    for a, b in zip(rows, current):
        assert (a["site"], a["start"]) == (b["site"], b["start"])
        if "missing" not in a:
            assert a == b
            retained += 1
        elif "missing" not in b:
            assert a["missing"] in ("guidance", "prior")
            extended += 1
    overview = dict(retained=retained, extended=extended, previous=PREVIOUS, repeats=survey)
    (output/"columns.json").write_text(json.dumps(overview, indent=2)+"\n")
    print(retained, extended, len(survey), sum(s["accepted"] for s in survey))


if __name__ == "__main__":
    repeat(*map(Path, sys.argv[1:]))
