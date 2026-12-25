"""Replay from archived inputs. No model calibration or data downloads."""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {
    "salt": ["salt.py flood", "salt.py autumn"],
    "port": ["port.py"],
    "maas": ["maas_faces.py", "maas_faces.py near"],
    "fish": ["whitefish.py"],
    "puget": ["puget.py", "local_tide.py", "confirm.py", "live_check.py"],
    "skagit": ["pulse.py"],
    "zeeland": ["survey.py dutch", "storage.py"],
    "newyork": ["storm.py", "meters.py", "junctions.py"],
    "bosporus": ["sign.py", "survey.py original bos"],
    "mississippi": ["outlets.py"],
}


def run(job):
    path = HERE.parent
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        map(
            str,
            [
                path,
                path / "second",
                path.parents[2] / "python",
                env.get("PYTHONPATH", ""),
            ],
        )
    )
    env.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
    env.setdefault("FDMR_EVIDENCE_ROOT", "/srv/fdmr-data")
    print("Running", job, flush=True)
    subprocess.run(
        [sys.executable, "-X", "utf8", *job.split()], cwd=HERE, env=env, check=True
    )


if __name__ == "__main__":
    jobs = [job for group in (sys.argv[1:] or GROUPS) for job in GROUPS[group]]
    with ThreadPoolExecutor(int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(run, jobs))
