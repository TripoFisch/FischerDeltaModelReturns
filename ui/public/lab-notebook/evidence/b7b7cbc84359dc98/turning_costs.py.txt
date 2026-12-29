"""Transfer angular momentum between neighboring turns without a fitted coefficient."""
import json
import numpy as np
from flow_truth import channels
from marsh import HERE,save

TRIALS=("spread","sharp","spatial","steep")


def curves(line,cut,width,frac):
    # Use the same smoothed planform and entry as the initial pressure study.
    def mean(d):
        v=np.linspace(max(d-width/2,cut),min(d+width/2,line.length),11)
        return np.mean([line.interpolate(s).coords[0] for s in v],axis=0)
    u=np.arange(cut+frac*width,line.length+.0001,width)
    tangent=np.diff([mean(v) for v in u],axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    ab,bc=tangent[:-1],tangent[1:]
    sin=ab[:,0]*bc[:,1]-ab[:,1]*bc[:,0]
    cos=(ab*bc).sum(axis=1)
    return np.arctan2(sin,cos)


def cost(turn):
    net=(np.r_[0,turn]+np.r_[turn,0])/2
    assert np.isclose(np.sum(net),np.sum(turn),atol=1.e-12)
    sharp=np.abs(turn)>.5
    return dict(original=np.sum(np.sin(turn)**2),
                spread=np.sum(np.sin(net)**2),
                sharp=np.sum(np.sin(turn[sharp])**2))


def main():
    primary=json.loads((HERE/"pressure-coefficients.json").read_bytes())
    measured=json.loads((HERE/"marsh-sections.json").read_bytes())
    geo=channels()
    rows={}
    for n,source in primary.items():
        row=rows[n]=dict(source)
        line=geo[int(n)][1]
        loss=[]
        for frac in (0,.25,.5,.75):
            angles=curves(line,measured[n]["start_m"],row["width"],frac)
            values=cost(angles)
            np.testing.assert_allclose(list(values.values()),list(cost(-angles[::-1]).values()),rtol=1e-10)
            loss.append(dict(offset_widths=frac,turns=len(angles),sharp_count=np.sum(abs(angles)>.5),
                             sharpest_radius_width=1/np.max(abs(angles)),**values))
        np.testing.assert_allclose(loss[0]["original"],row["loss"],atol=1e-10,rtol=1e-8)
        row["loss_alternatives"]=loss
        for name,use in zip(TRIALS,("spread","sharp","spread","sharp"),strict=True):
            amount=loss[0][use] if name in TRIALS[:2] else np.mean([x[use] for x in loss])
            row[name]=np.sqrt(row["original"]**2+amount*row["radius"]**(4/3)/(2*9.80665*row["length"]))
            assert np.isfinite(row[name]) and row[name]>=row["original"]
        print(n,*[round(row[k],5) for k in ("original","bend",*TRIALS)])
    save("turning-costs.json",rows)


if __name__=="__main__":
    main()
