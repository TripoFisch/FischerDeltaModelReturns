"""Download bounded DWR survey products. Original archives remain private."""
from __future__ import annotations

import argparse
from pathlib import Path
import time
import subprocess
import zipfile

from sections import digest, write

BASE = "https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/"
FILES = {
    "TPP": ("337b7678-410d-4d08-9b79-c47d980ed4f1/download/dem_south_delta_2m_20231103.zip", 52981652),
    "SSI": ("55d469b0-a073-4839-8b94-368dc5b6d4af/download/dem_north_delta_2m_20201130.zip", 135260085),
}


EXTENSION = {
    "SSI": ("3c488048-ed04-4f05-a9e9-790e405adf50/download/dem_sac_rvr_decker_isl_2m_20150914.zip", 1463961),
    "TPP": ("07a4aa7c-baaf-493a-8ae8-d83bdee13a7f/download/dem_south_delta_2m_lidar_20231220.zip", 199387776),
}


def collect(folder, extra=False):
    folder.mkdir(exist_ok=False)
    result = {}
    for site, (rel, size) in (EXTENSION if extra else FILES).items():
        path = folder / Path(rel).name
        url = BASE + rel
        entry = dict(url=url, bytes=size)
        try:
            # Use the provider's public download redirect unchanged. The original
            # Python client returned a storage-service error on that redirect.
            with path.open("xb") as out:
                proc = subprocess.run(["curl", "--silent", "--location", "--fail",
                                       "--proto", "=https", "--proto-redir", "=https",
                                       "--max-filesize", str(size), "--max-time", "180", url],
                                      stdout=out, check=False)
                if proc.returncode:
                    raise ValueError(f"curl returned {proc.returncode}")
            if path.stat().st_size != size:
                raise ValueError("unexpected archive size")
            with zipfile.ZipFile(path) as z:
                names = [r.filename for r in z.infolist() if r.filename.lower().endswith(".tif")]
            entry.update(sha256=digest(path), geotiffs=names)
        except (OSError, ValueError, zipfile.BadZipFile) as error:
            entry["error"] = str(error)[:160]
        result[site] = dict(entry, collected=int(time.time()))
        print(site, entry, flush=True)
    write(folder / "source.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--extra", action="store_true")
    collect(**vars(parser.parse_args()))
