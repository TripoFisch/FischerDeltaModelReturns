"""Report which temperatures and weather were demonstrably present at issue."""

from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys

from capture import DAY, END, FIELDS, HOUR, INFLOWS, SITES, series

HERE = Path(__file__).resolve().parent


def water(rows, start, check_clock=True):
    bins = set()
    last = None
    for t, _, _, written in rows:
        age = start - t
        if 0 <= age < 25 * HOUR and (not check_clock or 0 < written <= start):
            bins.add(age // HOUR)
            last = min(age, last) if last is not None else age
    return dict(hours=len(bins), latest_age_seconds=last, ok=len(bins) >= 20 and last <= 2 * HOUR)


def grid(rows, start):
    """Never stitch hours across issues. Use the latest valid issue with a future hour."""
    times = {}
    for field in FIELDS:
        for t, _, label, written in rows[field]:
            if not (start <= t < start + 14 * DAY and (t - start) % HOUR == 0 and 0 < written <= start):
                continue
            try:
                parsed = datetime.fromisoformat(label)
                if parsed.tzinfo is None:
                    continue
                issue = int(parsed.timestamp())
            except (ValueError, TypeError, OverflowError):
                continue
            if not 0 < issue <= written:
                continue
            times.setdefault(issue, {}).setdefault((t - start) // HOUR, set()).add(field)
    if not times:
        return dict(issue=None, hours=0, contiguous=0)
    issue = max(times)
    available = {i for i, values in times[issue].items() if values == set(FIELDS)}
    continuous = 0
    while continuous in available:
        continuous += 1
    return dict(issue=issue, hours=len(available), contiguous=continuous)


def check(data):
    assert data["cutoff"] == END
    items = data["series"]
    observed = {}
    metadata = []
    weather = {}
    forecasts = {}
    for row, (source, site, field, unit) in zip(items, series(), strict=True):
        assert row["key"] == [source, site, field]
        rows = row["rows"]
        if rows:
            assert row["unit"] == unit
            assert all(f <= END and (source == "nws-forecast" or t <= END) for t, _, _, f in rows)
            assert len({t for t, *_ in rows}) == len(rows)
        metadata.append(dict(key=row["key"], unit=row["unit"], rows=len(rows), too_late=row["too_late"]))
        if source == "nws-forecast":
            forecasts[field] = rows
        elif source == "cdec":
            observed[site] = rows
        else:
            # The weather summary covers the last 30 days, ending at the query cutoff.
            bins = {
                (END - t) // HOUR
                for t, _, _, written in rows
                if 0 <= END - t < 30 * DAY and 0 < written <= END
            }
            weather.setdefault(f"{source}/{site}", {})[field] = len(bins)
    starts = []
    for offset in range(30, -1, -1):
        start = END - offset * DAY
        gauges = {s: water(rows, start) for s, rows in observed.items()}
        naive = {s: water(rows, start, False) for s, rows in observed.items()}
        forecast = grid(forecasts, start)
        n = sum(gauges[s]["ok"] for s in SITES)
        starts.append(
            dict(
                time=datetime.fromtimestamp(start, timezone.utc).isoformat(),
                mature=offset >= 14,
                gauges=gauges,
                ignoring_start_write_time=[s for s, x in naive.items() if x["ok"]],
                n_study=n,
                n_inflow=sum(gauges[s]["ok"] for s in INFLOWS),
                weather=forecast,
                ready=n >= 4 and forecast["contiguous"] >= 120,
            )
        )
    count = sum(r["ready"] and r["mature"] for r in starts)
    return dict(
        metadata=metadata,
        weather_hours=weather,
        starts=starts,
        mature_eligible=count,
        historical_support=count >= 5,
        latest=starts[-1]["ready"],
    )


def main(path):
    compressed = path.read_bytes()
    receipt = json.loads(path.with_suffix(".receipt").read_bytes())
    assert receipt["filename"] == path.name and receipt["retrieved"] >= END
    assert receipt["sha256"] == hashlib.sha256(compressed).hexdigest()
    result = check(json.loads(gzip.decompress(compressed)))
    result.update(receipt=receipt)
    out = HERE / "availability.json"
    if out.exists():
        assert result == json.loads(out.read_bytes())
    else:
        with out.open("xb") as f:
            f.write((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
    a = result["starts"]
    print(len(a), sum(r["mature"] for r in a), result["mature_eligible"], result["latest"])
    print(
        "Forecast maximum common hours and contiguous hours",
        max(r["weather"]["hours"] for r in a),
        max(r["weather"]["contiguous"] for r in a),
    )
    print("Gauges and inflows at latest start", a[-1]["n_study"], a[-1]["n_inflow"])
    for site in SITES + INFLOWS:
        print(
            site,
            sum(r["gauges"][site]["ok"] for r in a),
            sum(site in r["ignoring_start_write_time"] for r in a),
            a[-1]["gauges"][site],
        )
    print("Atmosphere", result["weather_hours"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
