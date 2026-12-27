"""Capture range-verified upstream forecasts. Retain any existing verified sources."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import sys

from upper_reaches import HERE, H, LINKS, STEP, extract, read, save, source
import nwm_parts


def requests_for(info):
    assert all(x["passed"] for x in info["comparisons"])
    for slot in info["timing"]:
        cycle = slot["cycle"]
        for t in range(slot["start"], slot["end"]+STEP, STEP):
            assert (t-cycle)%STEP == 0
            for m in range(1, 5):
                yield cycle, m, (t-cycle)//H


def decode(data, ref, issue, member, lead):
    # Verify size, hashes, immutable entity, timing, IDs and the physical range.
    # The two Willamette sites are in the same block as the Louisiana archive.
    import h5py
    import numpy as np

    nwm_parts.verify(data, ref, issue, member, lead)
    a, b = ref["header"], ref["flow"]
    contents = data[:a["stop"]]+bytes(b["start"]-a["stop"])+data[a["stop"]:]+bytes(a["length"]-b["stop"])
    with h5py.File(BytesIO(contents)) as f:
        ids = f["feature_id"][:]
        flow = f["streamflow"]
        for rid in LINKS.values():
            i, = np.flatnonzero(ids == int(rid))
            part = flow.id.get_chunk_info(int(i)//flow.chunks[0])
            assert part.chunk_offset[0] <= i < part.chunk_offset[0]+flow.chunks[0]
            assert (part.byte_offset, part.size) == (b["start"], b["stop"]-b["start"])
    return extract(BytesIO(contents), issue, member, lead, LINKS.values())


def capture(folder, reuse, task):
    name, _ = source(*task)
    for location in (reuse, folder):
        if (location / (name+".json")).exists():
            break
    else:
        location = folder
        nwm_parts.get(folder, *task)
    receipt = read(location / (name+".json"))
    flows = decode((location / (name+".parts")).read_bytes(), receipt, *task)
    return name, dict(receipt=receipt, flows=flows)


def collect(folder, reuse):
    folder.mkdir(parents=True, exist_ok=True)
    tasks = list(dict.fromkeys(requests_for(read(HERE / "sources.json"))))
    result = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for n in range(0, len(tasks), 32):
            jobs = [pool.submit(capture, folder, reuse, task) for task in tasks[n:n+32]]
            result.update(job.result() for job in jobs)
            print(len(result), len(tasks), flush=True)
    save(HERE / "members.json", result)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
