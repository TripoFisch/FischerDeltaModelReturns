"""Keep issued archives immutable, outside notebook evidence. Do not open verification here."""

import json, os, hashlib, urllib.request, time
from pathlib import Path
from fdmr_adapters import cnrfc, cnrfc_hefs as hefs
from dataclasses import asdict
from datetime import datetime

P = Path(os.environ["SCR"]) / "forecasts"
P.mkdir(parents=True, exist_ok=True)


def obtain(issues, dest):
    records = {}
    for issue in issues:
        key = "LowerSacramento"
        url = f"{cnrfc.BASE}/csv/{issue}_{key}_csv_export.zip"
        p = P / (issue + ".zip")
        rec = records[issue] = {}
        try:
            if not p.exists():
                with urllib.request.urlopen(url, timeout=30) as z:
                    b = z.read()
                    assert len(b) < 6000000 and b.startswith(b"PK")
                    assert cnrfc.parse(b, ["FPOC1"])[0] == issue
                    p.write_bytes(b)
                    p.with_suffix(".json").write_text(
                        json.dumps(
                            dict(
                                url=url,
                                modified=z.headers.get("Last-Modified"),
                                read=int(time.time()),
                                sha256=hashlib.sha256(b).hexdigest(),
                            )
                        )
                    )
            rec["single"] = json.loads(p.with_suffix(".json").read_text())
        except Exception as e:
            rec["single"] = str(e)[:160]
        for group, points in (
            ("LowerSacramento", ["FPOC1", "VONC1"]),
            ("UpperSacramento", ["WLKC1"]),
        ):
            try:
                found = list((P / group / issue).glob("*/receipt.json"))
                a = (
                    hefs.load(found[0].parent, points)
                    if found
                    else hefs.fetch(P, group, issue, points)
                )
                rec[group] = asdict(a.receipt)
            except Exception as e:
                rec[group] = str(e)[:160]
            time.sleep(0.4)
        print(issue, [(k, str(v) if type(v) == str else "ok") for k, v in rec.items()])
        Path(dest + ".json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    import sys

    obtain(sys.argv[2:], sys.argv[1])
