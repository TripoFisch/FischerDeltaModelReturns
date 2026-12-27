"""Load only the upstream ensemble files selected before scoring."""

from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path
import sys

from season_cases import H, HERE, LEADS, LINKS, STEP, read, save, travel
from season_windows import schedule
from season_cases import STUDY
from river_files import requests_for
from season_ranges import capture


def assemble():
    info = read(HERE/"support.json")
    survey = read(HERE/"windows.json")
    dates = survey["screen"]
    assert dates == schedule(info, survey["issued"]) and dates["supported"]
    drivers = survey["issued"]
    timings = []
    for origin in dates["selected"]:
        cycle = ((origin-18*H)//STEP)*STEP
        edges = {str(age): {lid: travel.select(drivers, lid, origin, age)[1][-1][0] for lid in LINKS}
                 for age in (1, 6)}
        low = min(t for pair in edges.values() for t in pair.values())
        high = ceil((origin+max(LEADS)-min(travel.LAGS.values()))/STEP)*STEP
        assert cycle < low < high <= cycle+720*H and not low % STEP
        timings.append(dict(origin=origin, cycle=cycle, start=low, end=high, last=edges))
    comparisons = read(STUDY/"sources.json")["comparisons"]
    assert len(comparisons) == 30
    return dict(comparisons=comparisons, timing=timings)


def collect(folder, reuse):
    folder.mkdir(exist_ok=True, parents=True)
    tasks = list(dict.fromkeys(requests_for(assemble())))
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for n in range(0, len(tasks), 32):
            jobs = [pool.submit(capture, folder, reuse, task) for task in tasks[n:n+32]]
            results.update(job.result() for job in jobs)
            print(len(results), len(tasks), flush=True)
    save(HERE/"members.json", results)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
