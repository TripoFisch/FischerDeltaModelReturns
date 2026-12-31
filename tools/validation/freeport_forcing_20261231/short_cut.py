"""Post-declaration verification of the dead-end and source section."""
from pathlib import Path
import json
import sys

import h5py
import numpy as np

from freeport import (DAYS,MODELS,ARCHIVE,NODES,REACHES,window,network,origin,graph,channels,
                      digest,residual,storage,read)


def reduced(chart,net,q,volumes,ext,levels):
    # The signed end of 700 is now an independent upstream input to node 330.
    boundary = q[1:,REACHES.index(700),1]
    net_side = np.zeros_like(boundary)
    occupied = np.zeros_like(boundary)
    unresolved = np.zeros_like(boundary)
    tests = {}
    for i in range(REACHES.index(410),len(REACHES)):
        ch,node = REACHES[i],NODES[i]
        a,b = q[1:,i].T
        edge = q[1:,i-1,1]
        cols = [j for code,j in chart["external"][node]]
        side = ext[1:,cols].sum(axis=1)
        # Grouping external sources first changes the last few bits at
        # node 330. Reproduce the original grouping for the bitwise check
        # and retain the independent grouped sum for the segment account.
        other = np.column_stack([ext[1:,k] for name,k in chart["external"][node]
                                 if name!="sac"]+[np.zeros_like(boundary)])
        main = ext[1:,chart["column"]] if node==330 else np.zeros_like(boundary)
        diff = edge+other.sum(axis=1)+main-a
        total = .5*(abs(main)+abs(a)+abs(edge)+abs(other).sum(axis=1))
        tests[f"node{node}"] = residual(diff,total)
        net_side += side
        unresolved += diff
        local = .5*(abs(a)+abs(b))
        target = a-b
        occupied += target*(.5 if ch==414 else 1.)
        tests[f"native{ch}"] = residual(np.diff(volumes[:,i])/300.-target,local)
        table = storage(net,ch,levels[ch])
        tests[f"table{ch}"] = residual(np.diff(table)/300.-target,local)
    expected = boundary+net_side-unresolved-occupied
    np.testing.assert_allclose(expected,q[1:,-1].mean(axis=1),rtol=0.,atol=1.e-9)
    return boundary,occupied,unresolved,tests


def main(base,raw,out):
    out.mkdir(mode=0o700)
    proofs = {}
    for day in DAYS:
        record = read(raw/(day+".json"))
        old = raw/(day+".npz")
        assert record["digest"]==digest(old)
        with np.load(old,allow_pickle=False) as file:
            reference = {k:file[k] for k in file.files}
        tf = base/ARCHIVE
        t = window(day)
        net,_ = network.read(tf,origin(tf,t),2)
        with h5py.File(tf,"r") as h:
            chart = graph(net,h)
        assert chart["external"][703]==[]
        np.testing.assert_array_equal(reference["clock"],t[1:])
        proofs[day] = {}
        for m in MODELS[:2]:
            args = channels(None if m=="base" else tf,day,net,t)
            supply,stored,error,tests = reduced(chart,net,*args)
            original = record["closure"][m]
            assert all(tests[k]==original[k] for k in tests)
            wide = reference[m+"_storage"]
            old_residual = reference[m+"_numerical"]
            # The upper branch has only one outlet. Increasing its water
            # volume makes less water available to the downstream river.
            np.testing.assert_allclose(wide-stored+old_residual-error,-supply,rtol=0.,atol=1.e-9)
            tests_ok = all(r["passed"] for r in tests.values())
            except_tip = all(r["passed"] for k,r in original.items() if k!="node703")
            tip = original["node703"]
            proofs[day][m] = dict(full=all(x["passed"] for x in original.values()),
                reduced=tests_ok,wide_absolute=except_tip and tip["absolute_m3"]<=.001,
                terminal_absolute_m3=tip["absolute_m3"],max_discrepancy_m3s=tip["max_m3s"],
                channel700_rms=float(np.mean(supply**2)**.5),channel700_mean=float(supply.mean()),
                channel700_max=float(abs(supply).max()))
    (out/"cuts.json").write_text(json.dumps(proofs,indent=2,allow_nan=False)+"\n")
    print("Independent cut checked on all six starts.")


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
