"""Verify the release against two dated inventories and the previous scorecard."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "ui/public/lab-notebook"
VERSION = "2.1.5"
FIRST = "91de473a6e4fbb9b08d44045c3b34965c059562a8ceca77c6dfe6a86311d4170"
REPORT = "8a01cb48e7ef85753e53f23014da2038cc0425cf9aac62d678179a02df5ba5d8"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


def index(manifest):
    records = manifest["entries"]
    result = {row["id"]: row for row in records}
    check(manifest["schema"] == 1 and len(records) == len(result), "Invalid inventory")
    return result


def citations(row):
    # A saved script can move into the archive. The public bytes and
    # their addresses must remain available in the same multiplicities.
    return Counter((ev["url"], ev["sha256"]) for ev in row["evidence"])


def preserve(old, new):
    for name, row in old.items():
        check(name in new, f"Missing study {name}")
        check(new[name]["record_sha256"] == row["record_sha256"], f"Record drift {name}")
        check(citations(new[name]) == citations(row), f"Changed evidence {name}")


def history(first, checkpoint):
    check(sha(first) == FIRST, "Initial notebook differs from the registered revision")
    check(sha(checkpoint) == "357693341dd3bb088b0d5f650f78526321de1d7c285e492ebafe0b7224a75b71",
          "Overnight research checkpoint changed")
    original = index(load(first))
    previous = index(load(checkpoint))
    assembled = index(load(BOOK / "manifest.json"))
    preserve(original, previous)
    preserve(previous, assembled)
    unique = {}
    count = 0
    for name, row in assembled.items():
        filename = f"{name}.json"
        check(Path(filename).name == filename, name)
        for folder in (BOOK / "records", ROOT / "docs/lab-notebook/entries"):
            check(sha(folder / filename) == row["record_sha256"], filename)
        for item in row["evidence"]:
            url = item["url"]
            check(url.startswith("evidence/") and ".." not in url and "\\" not in url, url)
            if url not in unique:
                unique[url] = sha(BOOK / url)
            check(unique[url] == item["sha256"], url)
            count += 1
    return dict(initial=len(original), checkpoint=len(previous), current=len(assembled),
                citations=count, attachments=len(unique), prior_sha256=sha(checkpoint))


def compatibility(website):
    for rel in ("Cargo.toml", "python/pyproject.toml", "crates/fdmr-py/pyproject.toml"):
        data = tomllib.loads((ROOT / rel).read_text(encoding="utf-8"))
        package = data["workspace"]["package"] if rel == "Cargo.toml" else data["project"]
        check(package["version"] == VERSION, rel)
    for path in ("ui/package.json", "ui/package-lock.json"):
        package = load(ROOT / path)
        check(package["version"] == VERSION, path)
        if path.endswith("-lock.json"):
            check(package["packages"][""]["version"] == VERSION, "UI lock root")
    lock = tomllib.loads((ROOT / "Cargo.lock").read_text(encoding="utf-8"))
    crates = [p for p in lock["package"] if p["name"].startswith("fdmr-")]
    check(len(crates) == 5 and all(p["version"] == VERSION for p in crates), "Crate lock")

    folder = website / "site/dist/sturgeon/scorecards"
    old = folder / "2.1.4.json"
    new = folder / f"{VERSION}.json"
    digest = hashlib.sha256(old.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    check(digest == REPORT, "Archived comparison file changed")
    previous, current = load(old), load(new)
    check(previous["release"] == "2.1.4", "Control release")
    check(current == {**previous, "release": VERSION}, "Measured comparisons changed")
    regions = {r["id"] for r in current["regions"]}
    configs = {p.parent.name for p in (ROOT / "regions").glob("*/region.toml")
               if not p.parent.name.startswith("test-")}
    check(configs == regions and len(regions) == len(current["regions"]) == 9, "Regions")
    return dict(version=VERSION, regions=sorted(regions), original=digest, card=sha(new))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--history-only", action="store_true", help="Preflight only")
    modes.add_argument("--website", type=Path, help="Companion checkout with built site")
    args = parser.parse_args()
    result = {"history": history(args.initial, args.checkpoint)}
    if args.website:
        result["comparison"] = compatibility(args.website)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
