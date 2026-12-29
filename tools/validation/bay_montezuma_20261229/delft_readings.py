"""Graphical readings, in pixels of the embedded originals. SI elevations in output."""
from math import pi

import numpy as np
from PIL import Image
from delft_files import BASE
from marsh import HERE,save,sha

# Axis tick y at top and bottom, respective elevations in mm, x/y pixel
# centers of the measured symbols only. Origin is upper left at pixel zero.
PANELS={
 "inner": ("Im0",11.5,524.5,204,186,[123,212,300,389,477,565,654],
                                   [200,328,385,456,453,402,433]),
 "middle":("Im1",13,525,206,186,[121,207,293,379,465,550,637],
                                 [144,174,236,305,380,420,448]),
 "outer": ("Im2",11,525.5,210,188,[93,189,284,380,476,572,668],
                                   [151,116,135,205,343,468,493])}
REPLICA=(16,249,216,176,[589,518,447,376,305],[91,81,87,99,134],[122,154,164,175,173])
SECTIONS=(6,9,12,15,18)
ANGLES=(0,45,90,135,180,None,None)
AHEAD=(None,None,None,None,None,2.,4.)
R=4.25
LEG=6.
W=1.7


def chart(tag):
    return np.asarray(Image.open(BASE/(tag+".png")).convert("RGB")).astype(float)


def axis(y,top,bottom,upper,lower):
    return (upper-(y-top)*(upper-lower)/(bottom-top))/1000.


def pixels(im,x,y):
    return im[y-4:y+5,x-4:x+5,:]


def read(name):
    tag,t,b,v,w,X,Y=PANELS[name]
    rgb=chart(tag)
    threshold=8 if name=="outer" else 6
    # Includes a whole symbol radius plus tick and interpolation error.
    error=abs(axis(t+threshold,t,b,v,w)-axis(t,t,b,v,w))
    data=[]
    for i,(x,y) in enumerate(zip(X,Y)):
        p=pixels(rgb,x,y)
        black=(p.max(axis=2)<60)
        assert black.sum()>=30 and black[3:6,3:6].any()
        data.append(dict(x=x,y=y,z_m=axis(y,t,b,v,w),uncertainty_m=error,
                         on_axis=(name=="outer" and i==0)))
    return data


def replica():
    rgb=chart("Image63")
    t,b,v,w,X,U,L=REPLICA
    data=[]
    for i,(x,hi,lo) in enumerate(zip(X,U,L)):
        orange=pixels(rgb,x,hi)
        grey=pixels(rgb,x,lo)
        assert np.sum((orange[:,:,0]>198)&(orange[:,:,2]<85)&(orange[:,:,1]<150))>=30
        assert np.sum((np.ptp(grey,axis=2)<12)&(grey.mean(axis=2)>119)&(grey.mean(axis=2)<167))>=30
        data.append(dict(source_index=SECTIONS[i],x=x,y_outer=hi,y_inner=lo,
                   rise_m=axis(hi,t,b,v,w)-axis(lo,t,b,v,w),
                   uncertainty_m=2*abs(axis(t+6,t,b,v,w)-axis(t,t,b,v,w))))
    return data


def main():
    obs={s:read(s) for s in PANELS}
    second=replica()
    data=[]
    for i,(theta,d) in enumerate(zip(ANGLES,AHEAD)):
        stations=LEG+R*(pi*theta/180 if theta is not None else pi)+(d or 0.)
        p={s:r[i] for s,r in obs.items()}
        a,b,c=(p[s] for s in ("inner","middle","outer"))
        z=c["z_m"]-a["z_m"]
        u=c["uncertainty_m"]+a["uncertainty_m"]
        r=dict(section=i+1,angle_deg=theta,straight_after_m=d,
               distance_m=stations,pixels=p,rise_m=z,uncertainty_m=u,
               outer_from_center_m=c["z_m"]-b["z_m"],center_from_inner_m=b["z_m"]-a["z_m"])
        if theta is not None:
            w=second[i]
            r.update(replica=w,difference_m=z-w["rise_m"],within=bool(abs(z-w["rise_m"])<=u+w["uncertainty_m"]))
        data.append(r)
        print(i+1,round(1000*z,3),round(1000*u,3),r.get("within"))
    save("delft-observations.json",dict(source_sha256=sha(HERE/"delft-files.json"),width=W,
         center_radius=R,leg=LEG,bank_inset=.1,depth=.18,discharge=.189,
         lengths_m=[2*LEG+pi*R,2*LEG+pi*(R+.5*W)],readings=data))


if __name__=="__main__":main()
