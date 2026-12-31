"""Dry run against one earlier ledger. Never creates a prospective receipt."""
import base64
import os
from pathlib import Path
import sys
import tempfile
from contextlib import closing
import hashlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from freeze import DB, REHEARSAL, build, seal, sha, encode, require
from fdmr_runner import contest
from pairs import releases
from replay import CODES, retrieve


def main(store, destination):
    os.umask(0o077)
    source = store/"ledger/sf-bay-delta.sqlite"
    with closing(contest._read_only(source.resolve())) as db:
        pub, = db.execute("select published from publication_receipts where cycle=? and kind='live'",
                          (REHEARSAL,)).fetchone()
    stamp = REHEARSAL-120
    archive = store / "cnrfc-issues"
    choices = releases(archive, {k: ("FeatherYuba",v) for k,v in CODES.items()})
    selected = max(v for v in choices["FeatherYuba"] if max(v[:2]) <= stamp)
    file = next(f for f in (archive/"FeatherYuba").glob("*.zip") if sha(f.read_bytes()) == selected[-1])
    zipped = file.read_bytes()
    with closing(contest._read_only((store/"fdmr.sqlite").resolve())) as db:
        t, q = retrieve(db,"THA",stamp,stamp,False)
        raw = db.execute("SELECT t,value,fetched_at FROM obs WHERE series_id=("
                         "SELECT id FROM series WHERE source='cdec' AND site='THA' AND parameter='regulated_release') "
                         "AND t BETWEEN ? AND ? AND fetched_at<=? AND value IS NOT NULL ORDER BY t",
                         (stamp-96*3600,stamp,stamp)).fetchall()
    require(len(t) == len(q) == len(raw) >= 20, "Missing release history")
    readings = encode(raw)
    info = dict(captured=stamp,tag=file.stem,mtime_ns=file.stat().st_mtime_ns,
                zip_sha256=sha(zipped),series_sha256=sha(readings),series_count=len(raw))
    packet = dict(request=info,zip=base64.b64encode(zipped).decode(),series=base64.b64encode(readings).decode())
    with source.open("rb") as f:
        wire = sha(encode({DB: hashlib.file_digest(f,"sha256").hexdigest()}))
    with tempfile.TemporaryDirectory(dir=destination.parent) as d:
        root = Path(d)
        product = root/"historical"
        slot = product / DB
        slot.parent.mkdir(parents=True)
        slot.symlink_to(source.resolve())
        (product/"receipt.json").write_bytes(encode(dict(request=dict(issue=REHEARSAL,published=pub,
                                            revision="rehearsal"),bytes=source.stat().st_size,digest=wire)))
        (root/"receipt.json").write_bytes(encode(dict(request=info,type="rehearsal",sealed=stamp+1,
                                                       sha256=sha(encode(packet)))))
        (root/"THA.json").write_bytes(readings)
        (root/"FeatherYuba.zip").write_bytes(zipped)
        os.utime(root/"FeatherYuba.zip",ns=(info["mtime_ns"],info["mtime_ns"]))
        payload, receipt = build(product, root, True)
        seal(payload, receipt, destination)
        try:
            seal(payload, receipt, destination)
        except ValueError as ex:
            require(str(ex) == "Forecast has already been sealed", "Unexpected duplicate behavior")
            print("repeated lock refused")
        else:
            raise AssertionError("Forecast was mutable")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
