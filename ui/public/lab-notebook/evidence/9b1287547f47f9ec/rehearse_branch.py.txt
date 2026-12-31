"""Use one historical rehearsal to exercise the separate lock without creating a live issue."""
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import lock_branch as branch
import rehearsal
from verify_branch import validate

gate = branch.gate


def trial(store, first, second):
    def build(issue, preissue, historical):
        gate.require(historical is True, "Historical inputs required")
        # The original rehearsal constructs receipts in a temporary folder.
        # Keep the branch lock inside the same lifetime so the inputs match.
        raw,prior = gate.build(issue,preissue,True)
        gate.seal(raw, prior, first)
        body,meta = branch.build(issue,preissue,first,True)
        gate.require(gate.sha(gate.encode(raw))==body["previous_digest"],"Original output changed")
        return body,meta

    with patch.object(rehearsal,"build",side_effect=build):
        rehearsal.main(store,second)

    receipt = gate.read(second/"receipt.json")
    try:
        validate(second,receipt["sha256"],gate.STOP)
    except ValueError as err:
        gate.require(str(err)=="Wrong lock type","Unexpected verification rejection")
        print("historical verification rejected")
    else:
        raise AssertionError("Historical lock admitted as prospective")


if __name__=="__main__":
    trial(*map(Path,sys.argv[1:]))
