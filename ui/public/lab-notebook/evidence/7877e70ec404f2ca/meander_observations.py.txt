"""Reproducible numeric facts from Wark (1993), Appendix 5 and geometry figures."""
from math import pi,sin
import re

import pypdf
from meander_index import DIGEST,LINK,SOURCE,sha
from marsh import save

# This table selects experimentally supported conditions. No regression
# or solver output is used. Pages are physical PDF page numbers (1-based).
SELECT={20:(499,17),21:(500,16),201:(507,3),204:(508,3),207:(509,3)}
FT=.3048


def rows(doc,i):
    page,count=SELECT[i]
    data=doc.pages[page-1].extract_text()
    mark=re.search(r"^\s*%s\s+%s\s*$"%(i,count),data,flags=re.MULTILINE)
    assert mark and ("SDB"+str(i) if i<100 else "SDVB"+str(i)) in data
    out=[]
    for text in data[mark.end():].strip().splitlines()[:count]:
        vals=text.split()
        assert len(vals)==9
        dd,mm,yy=map(int,vals[:3])
        rate,h,x,S,_,temp=map(float,vals[3:])
        assert .019<=rate<1 and 55<h<300 and abs(h-x)<1 and .95<=S<=1.015
        entry=dict(q_m3_s=rate,recorded_depth_m=h*.001,corrected_depth_m=x*.001,
                   slope=S*.001)
        if i<=21:
            assert yy in (89,90) and 1<=dd<=31 and 1<=mm<=12
            entry.update(date=f"{1900+yy}-{mm:02}-{dd:02}",temperature_c=temp)
        else:
            assert dd==mm==yy==1 and h==x and temp==15 and S==1
        out.append(entry)
    assert len(out)==count
    return out


def shape(i):
    if i<100:
        # Figure 5.1, full valley, design. Two intervening
        # tangent lengths, four half turns of 60 degrees each.
        obj=dict(facility="FCF",bottom=.9,bank_depth=.15,side=1.,top=1.2,
              valley=10.,sinuosity=1.374,wavelength=12.,radius=2.743,
              crossover_rad=pi/3.,tangent=2.5,valley_slope=.000996)
    else:
        theta={201:pi/2,204:None,207:None}[i]
        s={201:1.571,204:1.400,207:1.200}[i]
        # Use the printed sinuosity in the hydraulic test.
        # Check the consistency of the two figures independently.
        if theta is None:
            lo,hi=0.,pi/2
            for _ in range(55):
                theta=.5*(lo+hi)
                if theta/sin(theta)<s:lo=theta
                else:hi=theta
        obj=dict(facility="WES",bottom=2*FT,bank_depth=.5*FT,side=.5,top=2.5*FT,
              valley=16*FT,sinuosity=s,wavelength=24*FT,
              radius={201:1.829,204:1.865,207:2.137}[i],
              crossover_rad=theta,tangent=0.,valley_slope=.001)
    a,r,b=obj["crossover_rad"],obj["radius"],obj["tangent"]
    from math import cos
    advance=4*r*sin(a)+2*b*cos(a)
    length=4*r*a+2*b
    assert abs(obj["bottom"]+2*obj["side"]*obj["bank_depth"]-obj["top"])<1e-9
    obj["angle_wavelength_m"]=advance
    obj["angle_sinuosity"]=length/advance
    assert abs(advance-obj["wavelength"])<.02
    assert abs(obj["sinuosity"]-length/advance)<.005
    return obj


def load():
    assert sha(SOURCE)==DIGEST
    doc=pypdf.PdfReader(SOURCE)
    result=dict(source=LINK,sha256=DIGEST,selection={})
    for key,(page,n) in SELECT.items():
        geom=shape(key)
        data=rows(doc,key)
        assert all((r["corrected_depth_m"]>geom["bank_depth"])==(key!=20) for r in data)
        result["selection"][str(key)]=dict(page=page,geometry=geom,runs=data)
        print(key,n,"Q",[round(r["q_m3_s"],6) for r in data],geom["angle_sinuosity"])
    assert sum(len(d["runs"]) for d in result["selection"].values())==42
    return result


if __name__=="__main__":
    save("meander-observations.json",load())
