"""Audit measured head and momentum at the tee. No fitted loss model."""
from itertools import product
from marsh import save
from flume_one import B,BLOCKS,locations

G=9.80665
RHO=1000.
N=(0.,.008,.009,.010)
LEVELS=["mean_m","median_m","arithmetic_m"]
BASE=(0,0,0,0,0)
SIGNS=list(product((-1,1),repeat=5))


def budget(key,mode,signs):
    c=BLOCKS[key]
    _,dist=locations(key)
    idx=(0,3,9)
    sections=[c["sections"][i] for i in idx]
    depths=[s[mode]+a*.000405 for s,a in zip(sections,signs[2:])]
    total=c["total_m3s"]
    qs=c["fraction"]*total*(1+.03*signs[0])
    qm=(1-c["fraction"])*total*(1+.03*signs[1])
    rates=[qs+qm,qm,qs]
    assert abs(rates[0]-sum(rates[1:]))<1e-14
    lengths=[B*(.5+sections[0]["coord"]),dist[3][1],dist[9][1]]
    vel=[q/(d*B) for q,d in zip(rates,depths)]
    kinetic=[v*v/(2*G) for v in vel]
    specific=[h+k for h,k in zip(depths,kinetic)]
    pressure=[.5*RHO*G*B*d*d for d in depths]
    adv=[RHO*u*q for u,q in zip(vel,rates)]
    mom=[a+b for a,b in zip(pressure,adv)]
    slopes=[v*v/((B*d)/(B+2*d))**(4/3) for v,d in zip(vel,depths)]
    energy=RHO*G*(rates[0]*specific[0]-qm*specific[1]-qs*specific[2])
    gauges={}
    for n in N:
        loss=[n*n*k*d for k,d in zip(slopes,lengths)]
        side=specific[0]-specific[2]-loss[0]-loss[2]
        main=specific[0]-specific[1]-loss[0]-loss[1]
        corrected=energy-RHO*G*sum(v*q for v,q in zip(loss,rates))
        assert abs(corrected-RHO*G*(side*qs+main*qm))<1e-8
        gauges[str(n)]=dict(main_mm=main*1000,side_mm=side*1000,residual_w=corrected,
                          side_scale=side/kinetic[2],incident_scale=side/kinetic[0])
    return dict(depth_m=depths,width_span_mm=[s["span_m"]*1000 for s in sections],
                q_m3s=rates,velocity_ms=vel,path_m=lengths,
                kinetic_mm=[x*1000 for x in kinetic],energy_m=specific,
                pressure_n=pressure,advective_n=adv,streamwise_wall_n=mom[1]-mom[0],
                side_wall_n=mom[2],dissipation_w=energy,recovery_mm=(depths[1]-depths[0])*1000,
                fraction=qs/rates[0],loss=gauges)


def bounds(values):
    return [min(values),max(values)]


def scale(a,b,positive):
    return max(a)/min(a) if (positive and min(b)>0 and min(a)>0) else None


def summary(mode,n,basis,corners):
    def cell(b):
        return b["loss"][str(n)]
    def check(rows):
        first=[cell(b)["incident_scale"] for b in rows]
        second=[cell(b)["side_scale"] for b in rows]
        positive=min(first)>0
        x=scale(first,second,positive)
        y=scale(second,first,positive)
        return dict(incident=first,side=second,incident_ratio=x,side_ratio=y,all_positive=positive,
             net_positive=all(cell(b)["residual_w"]>0 for b in rows),
             recovers=all(b["recovery_mm"]>0 and cell(b)["main_mm"]>0 for b in rows),
             factor_two=positive and 2*x<=y)
    nominal=check(basis)
    mixed=[check(a) for a in corners]
    cols={}
    for k in ("incident","side"):
        ranges=[bounds([m[k][j] for m in mixed]) for j in range(len(BLOCKS))]
        cols[k]=dict(ranges=ranges,overlap=max(l for l,h in ranges)<=min(h for l,h in ranges))
    tests={}
    for k in ("factor_two","recovers","all_positive","net_positive"):
        tests[k]=dict(pass_count=sum(m[k] for m in mixed),differences=sum(m[k]!=nominal[k] for m in mixed))
    cases=[]
    for j,base in enumerate(basis):
        def flags(b):
            return {"positive_side":cell(b)["side_mm"]>0,"positive_main":cell(b)["main_mm"]>0,
                    "level_rise":b["recovery_mm"]>0,"net_positive":cell(b)["residual_w"]>0,
                    "mass_valid":min(b["q_m3s"])>0 and 0<b["fraction"]<1}
        old=flags(base)
        flags_list=[flags(a[j]) for a in corners]
        cases.append({"base":old,"corners_false":{f:sum(not p[f] for p in flags_list) for f in old},
                  "differences":{f:sum(old[f]!=p[f] for p in flags_list) for f in old},
                  "range":{k:bounds([cell(a[j])[k] for a in corners]) for k in ("main_mm","side_mm","residual_w")}})
    return dict(n=n,base=nominal,coupled_corners=tests,independent=cols,case_flags=cases)


if __name__=="__main__":
    out=dict(order=list(BLOCKS),paths=["in","main","side"],corner_count=len(SIGNS),
             coefficients="unit momentum and kinetic, rectangular mean velocities",results={})
    assert len(SIGNS)==32 and len(BLOCKS)==3
    for mode in LEVELS:
        basis=[budget(key,mode,BASE) for key in BLOCKS]
        corners=[[budget(key,mode,u) for key in BLOCKS] for u in SIGNS]
        stats=[summary(mode,n,basis,corners) for n in N]
        out["results"][mode]=dict(sections=basis,summaries=stats)
        for f in stats:
            first=f["base"]
            print(mode,f["n"],first["incident_ratio"],first["side_ratio"],f["coupled_corners"]["factor_two"]["pass_count"])
    save("flume-head.json",out)
