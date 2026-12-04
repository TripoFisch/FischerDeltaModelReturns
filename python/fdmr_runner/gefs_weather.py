"""Collect GEFS on compute; transfer only verified compact forecasts to a runner.

The consumer commands require NumPy, but neither ecCodes nor native fdmr_py.
Raw NOAA indexes/GRIBs stay in the compute archive. An imported forecast is
eligible only after both complete capture and first receipt on this runner.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import tarfile
import time
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from fdmr_adapters import gefs

MAX_TRANSFER_BYTES = 16 * 1024 * 1024
FILES = ("manifest.json", "precipitation.npz")


def _bytes(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _validate(cycle: gefs.Cycle, areas: list[dict]) -> None:
    if (not cycle.complete or cycle.members != gefs.MEMBERS or cycle.manifest["horizon_hours"] != 384
            or gefs.areas_fingerprint(cycle.areas) != gefs.areas_fingerprint(areas)):
        raise ValueError("transfer needs a complete 31-member 384-hour GEFS cycle with the exact requested areas")


def export_cycle(cycle: gefs.Cycle, areas: list[dict]) -> bytes:
    """A bounded tar containing only the hash-validated manifest and arrays."""
    checked = gefs.load_cycle(cycle.directory)
    _validate(checked, areas)
    output = io.BytesIO()
    total = 0
    with tarfile.open(fileobj=output, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name in FILES:
            data = (checked.directory / name).read_bytes()
            total += len(data)
            if total > MAX_TRANSFER_BYTES - 10240:
                raise ValueError("GEFS compact forecast exceeds transfer limit")
            item = tarfile.TarInfo(name)
            item.size, item.mode, item.mtime = len(data), 0o644, checked.complete_at
            archive.addfile(item, io.BytesIO(data))
    data = output.getvalue()
    if len(data) > MAX_TRANSFER_BYTES:
        raise ValueError("GEFS compact forecast exceeds transfer limit")
    return data


def import_cycle(data: bytes, directory: Path, areas: list[dict], *, now: int | None = None) -> gefs.Cycle:
    """Validate before atomic publication; identical imports preserve first receipt.

    Only two named regular files are read, never extractall(). A conflicting
    replacement for an already captured issue is rejected, preserving history.
    """
    if len(data) > MAX_TRANSFER_BYTES:
        raise ValueError("GEFS transfer exceeds byte limit")
    now = int(time.time()) if now is None else now
    files = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
            for item in archive:
                if item.name not in FILES or item.name in files or not item.isfile():
                    raise ValueError("GEFS transfer must contain exactly two named regular files")
                if item.size <= 0 or item.size > MAX_TRANSFER_BYTES or sum(map(len, files.values())) + item.size > MAX_TRANSFER_BYTES:
                    raise ValueError("GEFS transfer entry exceeds byte limit")
                stream = archive.extractfile(item)
                if stream is None:
                    raise ValueError("unreadable GEFS transfer entry")
                payload = stream.read(item.size + 1)
                if len(payload) != item.size:
                    raise ValueError("truncated GEFS transfer entry")
                files[item.name] = payload
    except tarfile.TarError as error:
        raise ValueError("invalid GEFS compact tar") from error
    if set(files) != set(FILES):
        raise ValueError("GEFS transfer is missing its manifest or arrays")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".gefs-import-", dir=directory) as scratch:
        staging = Path(scratch) / "cycle"
        staging.mkdir()
        for name, payload in files.items():
            (staging / name).write_bytes(payload)
        cycle = gefs.load_cycle(staging)
        _validate(cycle, areas)
        if cycle.complete_at > now or cycle.issue > now:
            raise ValueError("GEFS archive claims future capture or issue time")
        if cycle.manifest.get("imported_at", 0) > now:
            raise ValueError("GEFS archive claims future prior import time")
        original_sha = hashlib.sha256(files["manifest.json"]).hexdigest()
        target = gefs.Archive(directory)._directory(cycle.issue, areas, 384)
        if target.exists():
            previous = gefs.load_cycle(target)
            _validate(previous, areas)
            if (previous.manifest.get("source_manifest_sha256") != original_sha
                    or previous.manifest["arrays_sha256"] != cycle.manifest["arrays_sha256"]):
                raise ValueError("conflicting GEFS replacement for an already imported issue")
            return previous
        cycle.manifest["imported_at"] = now
        cycle.manifest["source_manifest_sha256"] = original_sha
        (staging / "manifest.json").write_bytes(_bytes(cycle.manifest))
        (staging / "import-receipt.json").write_bytes(_bytes({
            "source_manifest_sha256": original_sha, "transfer_sha256": hashlib.sha256(data).hexdigest(),
            "arrays_sha256": cycle.manifest["arrays_sha256"], "imported_at": now,
        }))
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            staging.rename(target)
        except OSError:
            # Another importer can win the atomic rename. Accept only exactly
            # the same source capture, preserving the winner's first receipt.
            if not target.exists():
                raise
            previous = gefs.load_cycle(target)
            if previous.manifest.get("source_manifest_sha256") != original_sha:
                raise ValueError("concurrent conflicting GEFS import") from None
            return previous
    return gefs.load_cycle(target)


def collect_latest(archive: gefs.Archive, areas: list[dict], *, as_of: int | None = None) -> gefs.Cycle:
    """Choose one conservative issue with posted control and member30 endpoints.

    Publication of endpoints is only a cheap readiness probe. Full collection
    still validates every interval/member before the cycle can be selected.
    Issues are at least six hours old and at most 42 hours old, leaving enough
    of the384h product for a336h outlook. Failures retain earlier cached cycles.
    """
    as_of = int(time.time()) if as_of is None else as_of
    newest = (as_of - 6 * gefs.HOUR) // (6 * gefs.HOUR) * (6 * gefs.HOUR)
    for issue in range(newest, as_of - 42 * gefs.HOUR - 1, -6 * gefs.HOUR):
        cached = archive.load(issue, areas)
        if cached is not None and cached.eligible(as_of, as_of + 336 * gefs.HOUR):
            return cached
        try:
            for member in ("c00", "p30"):
                index = archive.get_file(gefs.source_url(issue, member, 384) + ".idx",
                                         timeout=15, retries=0, max_wait_s=0)
                gefs.apcp_range(index)
        except (OSError, RuntimeError, ValueError):
            continue
        return archive.collect(issue, areas)
    raise RuntimeError("no GEFS issue has the required published day16 endpoints")


def _timestamp(value: str) -> int:
    if value.isdigit():
        return int(value)
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise argparse.ArgumentTypeError("GEFS timestamps need an explicit UTC offset")
    return int(stamp.timestamp())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("collect", "export", "import"):
        child = sub.add_parser(command)
        child.add_argument("--archive", type=Path, required=True)
        child.add_argument("--areas", type=Path, required=True, help="JSON array of exact catchment definitions")
        if command in ("collect", "export"):
            child.add_argument("--issue", type=_timestamp, help="explicit UTC issue; default selects latest suitable issue")
        if command == "export":
            child.add_argument("--output", type=Path, help="default: binary stdout")
            child.add_argument("--as-of", type=_timestamp)
        if command == "import":
            child.add_argument("--input", type=Path, help="default: binary stdin")
    args = parser.parse_args(argv)
    areas = json.loads(args.areas.read_text(encoding="utf-8"))
    archive = gefs.Archive(args.archive)
    if args.command == "collect":
        cycle = archive.collect(args.issue, areas) if args.issue is not None else collect_latest(archive, areas)
        print(json.dumps({"directory": str(cycle.directory), "issue": cycle.issue, "complete": cycle.complete,
                          "complete_at": cycle.complete_at, "errors": cycle.manifest["errors"]}))
        return 0 if cycle.complete else 1
    if args.command == "export":
        now = int(time.time()) if args.as_of is None else args.as_of
        cycle = (archive.load(args.issue, areas) if args.issue is not None
                 else archive.latest(areas, as_of=now, required_end=now + 336 * gefs.HOUR))
        if cycle is None:
            raise ValueError("no complete GEFS archive is available for export")
        # Explicit issue enables scientific export of older archives. It never
        # bypasses capture/import cutoffs or changes operational eligibility.
        if cycle.complete_at is None or max(cycle.complete_at, cycle.manifest.get("imported_at", 0)) > now:
            raise ValueError("GEFS archive was not available by the export cutoff")
        data = export_cycle(cycle, areas)
        if args.output:
            args.output.write_bytes(data)
        else:
            sys.stdout.buffer.write(data)
        return 0
    if args.input:
        with args.input.open("rb") as stream:
            data = stream.read(MAX_TRANSFER_BYTES + 1)
    else:
        data = sys.stdin.buffer.read(MAX_TRANSFER_BYTES + 1)
    cycle = import_cycle(data, args.archive, areas)
    print(json.dumps({"directory": str(cycle.directory), "issue": cycle.issue,
                      "complete_at": cycle.complete_at, "imported_at": cycle.manifest["imported_at"]}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        print(f"GEFS: {error}", file=sys.stderr)
        raise SystemExit(1)
