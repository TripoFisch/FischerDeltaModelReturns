"""Retrospective clock checks for the exact early donors and weather packets."""

from datetime import datetime

from memory import readings


def clocks(conn, early, packet, receipt):
    issue = early["issue"]
    restart = early["restart"]
    utc = {
        k: int(datetime.fromisoformat(receipt[k]).timestamp())
        for k in ("issue", "cycle", "latest_noaa", "latest_surface")
    }
    assert issue == utc["issue"] == packet["issue"]
    assert packet["cycle"] == utc["cycle"] <= min(utc["latest_noaa"], utc["latest_surface"])
    assert max(utc["latest_noaa"], utc["latest_surface"]) <= issue
    assert packet["driver_sha256"] == receipt["driver_digest"]
    by_site = {}
    for name, record in early["donors"].items():
        if "difference" not in record:
            continue
        rows = readings(conn, name, early["warm_start"], restart)
        assert len(rows) == record["n"] and max(rows) == record["last"] <= restart
        times = [r[1] for r in rows.values()]
        by_site[name] = {
            "n": len(rows),
            "by_restart": sum(t <= restart for t in times),
            "by_issue": sum(t <= issue for t in times),
            "last_measurement": max(rows),
            "first_retrieval": min(times),
        }
    return {"utc": utc, "by_site": by_site}
