"""Verify the release against two dated inventories and the previous scorecard."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "ui/public/lab-notebook"
VERSION = "2.1.6"
FIRST = "f85bfba3f03fa2be04db0fc1739893ff6437c28421b7d2d8eeed57499ad29ef4"
REPORT = "ac445cf6a5e3af85338507d3c3664a1914d3702655d5e6492d66753d50014160"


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


def preserve(old, new, *, check_relinks=False):
    archived = {f"delta-{part}-20261230" for part in (
        "cutoff-observed", "flood-parts", "pump-driver", "pump-steps",
    )} if check_relinks else set()
    seen = set()
    for name, row in old.items():
        check(name in new, f"Missing study {name}")
        digest = new[name]["record_sha256"]
        if name in archived:
            # Only the source path changed. Reverse that single prefix and
            # require an exact match of the original file, including spacing.
            data = (BOOK / "records" / f"{name}.json").read_bytes()
            prefix = f"docs/lab-notebook/snapshots/{name}/".encode()
            check(data.count(prefix) == 1, f"Unexpected archive paths for {name}")
            digest = hashlib.sha256(data.replace(prefix, b"")).hexdigest()
            seen.add(name)
        check(digest == row["record_sha256"], f"Record drift {name}")
        check(citations(new[name]) == citations(row), f"Changed evidence {name}")
    check(seen == archived, "Missing archived study")


def history(first, checkpoint):
    check(sha(first) == FIRST, "Initial notebook differs from the registered revision")
    check(sha(checkpoint) == "1daea76c91032d14898c7f89d761a6b1d3a150a8920021132a60bb8472f4931a",
          "Research checkpoint changed")
    original = index(load(first))
    previous = index(load(checkpoint))
    assembled = index(load(BOOK / "manifest.json"))
    preserve(original, previous, check_relinks=True)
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
    old = folder / "2.1.5.json"
    new = folder / f"{VERSION}.json"
    digest = hashlib.sha256(old.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    check(digest == REPORT, "Archived comparison file changed")
    previous, current = load(old), load(new)
    check(previous["release"] == "2.1.5", "Control release")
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
