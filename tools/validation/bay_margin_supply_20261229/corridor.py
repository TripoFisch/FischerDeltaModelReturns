"""Directed link travel cost, using only the prelaunch flow window."""
import heapq
from collections import defaultdict
import numpy as np


def reverse(edges,target):
    cost={target:0.}
    paths={target:[]}
    work=[(0.,target)]
    while work:
        elapsed,vertex=heapq.heappop(work)
        if elapsed>cost[vertex]:
            continue
        for donor,step in edges.get(vertex,[]):
            revised=elapsed+step
            if revised<cost.get(donor,float("inf")):
                cost[donor]=revised
                paths[donor]=[vertex]+paths[vertex]
                heapq.heappush(work,(revised,donor))
    return cost,paths


def transit(nodes,net,w,i):
    assert i>=299 and 171 in nodes
    edges=defaultdict(list)
    q=w.flow[i-299:i+1].astype(float).mean(axis=2)
    vol=w.volume[i-299:i+1].astype(float)
    assert q.shape==vol.shape and len(q)==300
    # Length / speed equals volume / flux for each link. Dry intervals
    # contribute no transport. A reversal can create two different costs.
    rate=np.divide(q,vol,out=np.zeros_like(q),where=vol>0.)
    for sign in (1,-1):
        average=np.maximum(sign*rate,0.).mean(axis=0)
        for j in np.flatnonzero(average>0.):
            left=int(net.up[j])
            right=int(net.down[j])
            if sign<0:
                left,right=right,left
            edges[right].append((left,float(1./(3600*average[j]))))
    cost,paths=reverse(edges,list(nodes).index(171))
    # Synthetic inter-section nodes are tuple labels, not public integers.
    # Keep them distinct during the search and stringify only for the record.
    def label(value):
        return str(value) if isinstance(value,tuple) else int(value)
    selected=[j for j in cost if not isinstance(nodes[j],tuple)]
    return ({label(nodes[j]):cost[j] for j in selected},
            {label(nodes[j]):[label(nodes[k]) for k in paths[j]] for j in selected})
