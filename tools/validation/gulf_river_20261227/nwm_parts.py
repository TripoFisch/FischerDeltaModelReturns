"""Collect only HDF5 metadata, reach identification and the flow chunk for the linked gauges."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import threading
import time

from gulf_members import extract, source
from gulf_products import HERE, instant, read, save

LINKS = {"07374000": "19088319", "07374525": "22798749"}
HEAD = 680000
LOCAL = threading.local()


def starts():
    audit = read(HERE / "discharge.json")["audit"]["summary"]
    dates = sorted({day for site in LINKS for day in audit[site]["eligible"]})
    assert all(audit[site]["passed"] for site in LINKS)
    assert read(HERE / "archive.json")["comparison"]["passed"]
    for day in dates:
        yield instant(day + "T00:00Z")


def fetch(url, start, end, previous=None):
    import requests

    if not hasattr(LOCAL, "session"):
        LOCAL.session = requests.Session()
    headers = {"Range": f"bytes={start}-{end-1}", "Accept-Encoding": "identity"}
    if previous is not None:
        headers["If-Match"] = previous["etag"]
    with LOCAL.session.get(url, headers=headers, timeout=(12, 25), stream=True) as r:
        r.raise_for_status()
        prefix = f"bytes {start}-{end-1}/"
        assert r.status_code == 206 and r.headers["Content-Range"].startswith(prefix)
        size = int(r.headers["Content-Range"].split("/")[-1])
        assert end <= size <= 12000000
        data = r.raw.read(end-start+1)
        assert len(data) == end-start
        record = dict(length=size, modified=int(parsedate_to_datetime(r.headers["Last-Modified"]).timestamp()),
                      etag=r.headers["ETag"], retrieved=int(time.time()), start=start, stop=end,
                      sha256=sha256(data).hexdigest())
        if previous:
            assert all(record[k] == previous[k] for k in ("length", "modified", "etag"))
        return data, record


def layout(head, length):
    import h5py
    import numpy as np

    with h5py.File(BytesIO(head + bytes(length-len(head)))) as ds:
        ids = ds["feature_id"]
        # Never read an ID or flow from a gap in the compact file.
        for i in range(ids.id.get_num_chunks()):
            info = ids.id.get_chunk_info(i)
            assert info.byte_offset + info.size <= len(head)
        keys = ids[:]
        stream = ds["streamflow"]
        ranges = set()
        for rid in LINKS.values():
            pos, = np.flatnonzero(keys == int(rid))
            part = stream.id.get_chunk_info_by_coord((int(pos),))
            assert part.chunk_offset[0] <= pos < part.chunk_offset[0]+stream.chunks[0]
            ranges.add((part.byte_offset, part.byte_offset+part.size))
        start, stop = ranges.pop()
        assert not ranges and len(head) <= start < stop <= length
        return start, stop


def verify(data, receipt, issue, member, hour):
    name, url = source(issue, member, hour)
    assert receipt["url"] == url and receipt["name"] == name
    head, body = receipt["header"], receipt["flow"]
    assert all(head[k] == body[k] for k in ("length", "modified", "etag"))
    assert head["start"] == 0 and head["stop"] == HEAD
    assert len(data) == HEAD + body["stop"] - body["start"]
    for meta, block in [(head, data[:HEAD]), (body, data[HEAD:])]:
        assert sha256(block).hexdigest() == meta["sha256"]
        assert issue <= meta["modified"] <= meta["retrieved"]
    start, stop = layout(data[:HEAD], head["length"])
    assert (start, stop) == (body["start"], body["stop"])
    contents = data[:HEAD]+bytes(start-HEAD)+data[HEAD:]+bytes(head["length"]-stop)
    return extract(BytesIO(contents), issue, member, hour, LINKS.values())


def get(folder, issue, member, hour):
    name, url = source(issue, member, hour)
    payload = folder / (name+".parts")
    record = folder / (name+".json")
    if not record.exists():
        header, first = fetch(url, 0, HEAD)
        a, b = layout(header, first["length"])
        chunk, second = fetch(url, a, b, first)
        receipt = dict(name=name, url=url, header=first, flow=second)
        data = header+chunk
        verify(data, receipt, issue, member, hour)
        if not payload.exists():
            with payload.open("xb") as stream:
                stream.write(data)
        assert payload.read_bytes() == data
        save(record, receipt)
    return name


def collect(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for issue in starts():
            for member in range(1, 5):
                jobs = [pool.submit(get, folder, issue, member, d*24) for d in range(1, 15)]
                for job in jobs:
                    job.result()
                print(datetime.fromtimestamp(issue, timezone.utc).date(), member, flush=True)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
