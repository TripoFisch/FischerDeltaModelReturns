"""Run the original river checks in a fresh, digest-verified historical export."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

PIN = "4f1bd0c0d79e63fe02743f35cab918ae3843e292"
BASE = Path(__file__).resolve().parents[3]
VALIDATION = Path("tools/validation")
TESTS = {"feather": "feather_branch_20261231/test_branch.py",
         "vernalis": "vernalis_forward_20261231/test_vlock.py"}
LEDGER = Path("python/fdmr_runner/ledger.py")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def registered(which):
    path = VALIDATION / Path(TESTS[which]).parent / "registered.json"
    content = subprocess.check_output(["git", "show", PIN+":"+path.as_posix()], cwd=BASE)
    if (BASE/path).read_bytes() != content:
        raise ValueError("Current registration differs from the original")
    return json.loads(content)["source"]


def mismatch(root, manifest):
    changed = []
    for rel, expected in manifest.items():
        p = root/rel
        if not p.resolve().is_relative_to(root) or not p.is_file() or digest(p) != expected:
            changed.append(rel)
    return changed


@contextmanager
def export(which):
    manifest = registered(which)
    # Restore the complete runner modules as well as each small study folder.
    paths = {"python", *(str(Path(k).parent) for k in manifest if k.startswith("tools/")),
             *(k for k in manifest if k.startswith("regions/"))}
    for extra in ("salt_provenance", "river_offset", "river_memory", "feather_transit",
                  "vernalis_transfer", "feather_arrival", "feather_forward", "river_residual"):
        paths.add(str(VALIDATION/(extra+"_20261231")))
    with TemporaryDirectory(prefix="sturgeon-registered-") as folder:
        root = Path(folder).resolve()
        with subprocess.Popen(["git", "archive", "--format=tar", PIN, "--", *sorted(paths)],
                              cwd=BASE, stdout=subprocess.PIPE) as proc:
            with tarfile.open(fileobj=proc.stdout, mode="r|") as bundle:
                for member in bundle:
                    if not member.isdir() and not member.isfile():
                        raise ValueError("Unexpected archive member")
                    bundle.extract(member, path=root, filter="data")
            if proc.wait():
                raise RuntimeError("Cannot recover the original study files")
        different = mismatch(root, manifest)
        if different:
            raise ValueError(different)
        yield root


def check(which):
    with export(which) as root:
        manifest = registered(which)
        script = VALIDATION/TESTS[which]
        if digest(BASE/script) != digest(root/script):
            raise ValueError("The control itself changed")
        env = dict(os.environ)
        # The old routing modules come first. Installed binary dependencies
        # remain available, but a working tree cannot shadow the old ledger.
        deps = [root/"python", root/script.parent]
        deps += sorted(p for p in (root/VALIDATION).iterdir() if p.is_dir())
        env["PYTHONPATH"] = os.pathsep.join([*(str(d) for d in deps), env.get("PYTHONPATH", "")])
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        result = {"source": PIN, "matches": len(manifest), "ledger": digest(root/LEDGER)}
        (root/LEDGER).chmod(0o600)
        with (root/LEDGER).open("ab") as f:
            f.write(b"\n")
        if mismatch(root, manifest) != [LEDGER.as_posix()]:
            raise ValueError("Failed to detect a one-byte alteration")
        result["alterationRejected"] = True
        original = subprocess.check_output(["git", "show", PIN+":"+LEDGER.as_posix()], cwd=BASE)
        (root/LEDGER).write_bytes(original)
        if mismatch(root, manifest):
            raise ValueError("Restoration failed")
        print(json.dumps(result, sort_keys=True), flush=True)
        subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "-p",
                        "no:cacheprovider", str(script)], cwd=root, env=env, check=True)


if __name__ == "__main__":
    for selected in (sys.argv[1:] or TESTS):
        check(selected)
