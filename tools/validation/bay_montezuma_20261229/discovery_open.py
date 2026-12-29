"""Discovery Bay physical port alternatives with identical initial water and salt."""
from copy import deepcopy
from heapq import heappush,heappop
import inspect
import json
from unittest.mock import patch
import sys

import node197_cases as test
from node197_cases import ci,ts,HERE,MC,sha,save,np

# p = inflow share at the eastern connection, k = combined ebb relative
# to one original flood opening. A terrain-dependent share is withheld.
OPTIONS={"oopen":(.5,2.),"ototal":(.5,1.)}


def nearby(g,labels):
    """Along-channel distance to an opening. No shortcut across a pool."""
    net=g.net
    out={int(k):[] for k in range(net.nodes)}
    for u,v,d in zip(net.up,net.down,net.length):
        out[u].append((v,d))
        out[v].append((u,d))
    ends=[g.node_ids.index(x) for x in (197,198)]
    def shortest(seed):
        reached={}
        queue=[(0.,seed)]
        while queue:
            d,u=heappop(queue)
            if u in reached:continue
            reached[u]=d
            for v,m in out[u]:
                if v not in reached:heappush(queue,(d+m,v))
        return reached

    distances=list(map(shortest,ends))
    sites={}
    for name,j,d,*_ in labels:
        u,v,L=net.up[j],net.down[j],net.length[j]
        best=min(min(a.get(u,np.inf)+d,a.get(v,np.inf)+L-d) for a in distances)
        sites[name]=dict(channel=g.channel_ids[j],m=d,length=L,distance=best if np.isfinite(best) else None)
    return sites


def support():
    data=json.loads((HERE/"node-197-geometry.json").read_bytes())
    result={}
    for name in ("east","west"):
        trials=data["traces"][name]["trials"]
        primary=trials["center"]["levels"]["1.0"]
        result[name]=dict(rate=primary["valid_rate"],covered=primary["continuous"],
            robustness=min(v["levels"]["1.0"]["inside"] for v in trials.values()))
    assert all(not v["covered"] and v["rate"]<.7 for v in result.values())
    return result


def run(c,arm):
    mode=arm.removesuffix("t")
    p,k=OPTIONS[mode]
    stamp=dict(rule=mode,share=p,combined_ebb=k,geometry=support())
    expand=ci.runner.expand
    advance=ci.breach.qd.run
    def physical(net,h,*args,**kw):
        outcome=expand(net,h,*args,**kw)
        j=net.pool_names.index("discovery_bay")
        section,ports,inflow=net.pools[j]
        base=deepcopy(ports)
        east,west=ports
        assert [net.node_ids[r[0]] for r in ports]==[197,198]
        assert east[1]==west[1]==west[2] and east[2]==0 and east[3]==west[3]==-1
        assert not east[-1] and not west[-1]
        a=east[1]
        assert abs(a-1125.*.3048**2)<1.e-12
        for i,(record,f) in enumerate(zip(base,(p,1.-p))):
            ports[i]=(record[0],2.*f*a,k*f*a,*record[3:])
        assert abs(sum(v[1] for v in ports)-2*a)<1.e-10 and abs(sum(v[2] for v in ports)-k*a)<1.e-10
        stamp.update(previous=base,candidate=ports,area=section)
        return outcome
    def assign(*args,**kw):
        if len(args)>=6 and args[5] and hasattr(args[0],"flow"):
            stamp["distances"]=nearby(args[2],args[5])
        return advance(*args,**kw)
    # Reuse the instrumented runner while testing a different constraint.
    # Only its assertion that ebb is prohibited has to change.
    original="east[1]==west[1] and east[2]==0 and west[1]==west[2]"
    altered="east[1]==west[1] and east[2]==west[2] and 0<east[2]<=east[1]"
    code=inspect.getsource(test.main)
    assert code.count(original)==1
    make={}
    exec(compile(code.replace(original,altered),"<two-entrances>","exec"),vars(test),make)
    with (patch.dict(test.NEWTON,{mode:""}),patch.object(ci.runner,"expand",physical),
          patch.object(ci.breach.qd,"run",assign)):
        make["main"](c,arm)
    proof=ts.trace(c,arm)
    assert proof["equation"]["law"]["ports"]==[list(v) for v in stamp["candidate"]]
    stamp["distances"]={s:v for s,v in stamp["distances"].items() if s in ci.REF["labels"]}
    assert len(stamp["distances"])==43
    proof["opening"]=stamp
    save(c+"-"+arm+"-trace.json",proof)


if __name__=="__main__":run(*sys.argv[1:])
