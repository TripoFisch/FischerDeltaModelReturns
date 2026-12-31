"""Reconstruct a separate dry lock from the historical ledger and earlier archive."""
from pathlib import Path
from contextlib import closing
import base64
import os
import hashlib
import sys
import tempfile

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lock_vernalis import gate,POINTS,build,require
from verify_vernalis import validate
from fdmr_runner import contest
from generate import site_id
from pairs import releases


def run(store,earlier,destination):
    issue=gate.REHEARSAL
    stamp=issue-120
    os.umask(0o077)
    source=store/"ledger/sf-bay-delta.sqlite"
    with closing(contest._read_only(source.resolve())) as db:
        pub,=db.execute("SELECT published FROM publication_receipts WHERE cycle=? AND kind='live'",(issue,)).fetchone()
    with closing(contest._read_only((store/"fdmr.sqlite").resolve())) as db:
        acquired=db.execute("SELECT t,value,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? "
                            "AND fetched_at<=? AND value IS NOT NULL ORDER BY t",
                            (site_id(db),stamp-4*gate.DAY,stamp,stamp)).fetchall()
    readings=gate.encode(acquired)
    archive=store/"cnrfc-issues"
    options=releases(archive,{k:("SanJoaquin",v) for k,v in POINTS.items()})["SanJoaquin"]
    chosen=max((r for r in options if max(r[:2])<=stamp),key=lambda r:r[0])
    path=next(p for p in (archive/"SanJoaquin").glob("*.zip") if gate.sha(p.read_bytes())==chosen[3])
    payload=path.read_bytes()
    head=dict(captured=stamp,tag=path.stem,mtime_ns=path.stat().st_mtime_ns,zip_sha256=gate.sha(payload),
              series_sha256=gate.sha(readings),series_count=len(acquired))
    packet=dict(request=head,zip=base64.b64encode(payload).decode(),series=base64.b64encode(readings).decode())
    with source.open("rb") as f:
        wire=gate.sha(gate.encode({gate.DB:hashlib.file_digest(f,"sha256").hexdigest()}))
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        root=Path(scratch)
        ledger=root/"historical"
        slot=ledger/gate.DB
        slot.parent.mkdir(parents=True)
        slot.symlink_to(source.resolve())
        (ledger/"receipt.json").write_bytes(gate.encode(dict(request=dict(issue=issue,published=pub,
                     revision="rehearsal"),bytes=source.stat().st_size,digest=wire)))
        (root/"receipt.json").write_bytes(gate.encode(dict(request=head,type="rehearsal",sealed=stamp+1,
                                                           sha256=gate.sha(gate.encode(packet)))))
        (root/"11303500.json").write_bytes(readings)
        (root/"SanJoaquin.zip").write_bytes(payload)
        os.utime(root/"SanJoaquin.zip",ns=(head["mtime_ns"],head["mtime_ns"]))
        body,receipt=build(ledger,root,True)
        # Matching an already frozen cohort proves identical hydraulic inputs at this rehearsal start.
        with np.load(earlier/("vernalis-"+str(issue)+".npz"),allow_pickle=False) as controls:
            for key,values in body["forecast"].items():
                np.testing.assert_array_equal(values,controls[key])
        print("Matched earlier trajectories",len(body["forecast"]))
        gate.seal(body,receipt,destination)
        try:
            gate.seal(body,receipt,destination)
        except ValueError as e:
            require(str(e)=="Forecast has already been sealed","Unexpected retry behavior")
        else:
            raise AssertionError("Accepted duplicate")
        try:
            validate(destination,gate.read(destination/"receipt.json")["sha256"],gate.STOP)
        except ValueError as e:
            require(str(e)=="Wrong forecast type","Unexpected rejection")
        else:
            raise AssertionError("Admitted a rehearsal")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
