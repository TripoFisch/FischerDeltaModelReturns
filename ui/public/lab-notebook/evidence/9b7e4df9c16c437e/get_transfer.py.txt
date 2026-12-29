"""Single-product prior revisions, independently archived by date."""

from issued_flow import P, Path, cnrfc, json, time, urllib, hashlib

dates = [
    time.strftime(
        "%Y%m%d%H", time.gmtime(cnrfc.issue_time("2026050112") + i * 15 * 86400)
    )
    for i in range(14)
]
out = {}
for original in dates:
    issue = time.strftime("%Y%m%d%H", time.gmtime(cnrfc.issue_time(original)))
    assert issue.startswith("2026")
    p = P / (issue + ".zip")
    url = f"{cnrfc.BASE}/csv/{issue}_LowerSacramento_csv_export.zip"
    try:
        if not p.exists():
            with urllib.request.urlopen(url, timeout=30) as z:
                b = z.read()
                assert len(b) < 6000000 and cnrfc.parse(b, ["VONC1"])[0] == issue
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
        out[issue] = json.loads(p.with_suffix(".json").read_text())
    except Exception as e:
        out[issue] = str(e)[:120]
    time.sleep(0.4)
Path("freeport-challenge.json").write_text(json.dumps(out, indent=2) + "\n")
print(len(out), sum(type(o) == dict for o in out.values()))
