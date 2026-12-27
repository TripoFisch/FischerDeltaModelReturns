"""Read only requested reach data even when the older flow block overlaps the header."""

from hashlib import sha256
from io import BytesIO
from time import sleep

from upper_reaches import LINKS, extract, read, save, source
from nwm_parts import fetch, HEAD


def limits(data, length):
    import h5py
    import numpy as np

    assert len(data) == HEAD
    with h5py.File(BytesIO(data+bytes(length-HEAD))) as f:
        ids = f["feature_id"]
        for i in range(ids.id.get_num_chunks()):
            part = ids.id.get_chunk_info(i)
            assert part.byte_offset+part.size <= HEAD
        ids = ids[:]
        flow = f["streamflow"]
        blocks = set()
        for rid in LINKS.values():
            j, = np.flatnonzero(ids == int(rid))
            part = flow.id.get_chunk_info(int(j)//flow.chunks[0])
            assert part.chunk_offset[0] <= j < part.chunk_offset[0]+flow.chunks[0]
            blocks.add((part.byte_offset, part.byte_offset+part.size))
        (low, high), = blocks
        # The earlier archive put the whole country into one flow chunk.
        assert HEAD < high <= length
        return max(HEAD, low), high


def verify(data, receipt, task):
    name, url = source(*task)
    assert (receipt["name"], receipt["url"]) == (name, url)
    head, block = receipt["header"], receipt["flow"]
    assert all(head[k] == block[k] for k in ("length", "modified", "etag"))
    assert (head["start"], head["stop"]) == (0, HEAD)
    for ref, segment in ((head, data[:HEAD]), (block, data[HEAD:])):
        assert ref["stop"]-ref["start"] == len(segment)
        assert sha256(segment).hexdigest() == ref["sha256"]
        assert task[0] <= ref["modified"] <= ref["retrieved"]
    low, high = limits(data[:HEAD], head["length"])
    assert (low, high) == (block["start"], block["stop"])
    content = data[:HEAD]+bytes(low-HEAD)+data[HEAD:]+bytes(head["length"]-high)
    return extract(BytesIO(content), *task, LINKS.values())


def get(url, lo, hi, ref=None):
    from requests.exceptions import ConnectionError, Timeout

    for attempt in range(3):
        try:
            return fetch(url, lo, hi, ref)
        except (ConnectionError, Timeout):
            if attempt == 2:
                raise
            sleep(2**(attempt+1))


def capture(folder, reuse, task):
    name, url = source(*task)
    for location in (reuse, folder):
        path = location / (name+".json")
        payload = location / (name+".parts")
        if path.exists():
            record = read(path)
            result = verify(payload.read_bytes(), record, task)
            break
    else:
        header, first = get(url, 0, HEAD)
        start, end = limits(header, first["length"])
        flow, second = get(url, start, end, first)
        data = header+flow
        record = dict(name=name, url=url, header=first, flow=second)
        result = verify(data, record, task)
        if not payload.exists():
            with payload.open("xb") as out:
                out.write(data)
        assert payload.read_bytes() == data
        save(path, record)
    return name, dict(receipt=record, flows=result)
