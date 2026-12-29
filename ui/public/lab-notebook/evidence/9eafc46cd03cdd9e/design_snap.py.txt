"""Snap fixed design locations to the prescribed exterior-facing edges of the old grid."""
from zipfile import ZipFile
import json

import numpy as np
from bradmoor import load_footprint, IN, SOUTH,NORTH,EAST,WEST,KX,KY
from marsh import save,HERE

# Use the pre-project levee tangent in design image pixels. In local
# east/north coordinates, the left-hand side of this vector is north.
SEGMENTS={
    "EB1":(584,99,627,31,1),
    "EB2":(720,122,814,196,1),
    "EB5":(936,772,1009,780,-1),
    "EB6":(723,897,808,782,-1),
    "EB8":(346,865,461,925,-1),
}
# Assign the shore to the physically adjacent channel before choosing
# the closest endpoint. EB1 lies at the eastern edge of Nurse Slough.
CHANNEL={"EB1":498,"EB2":503,"EB5":505,"EB6":505,"EB8":498}
OUT={WEST:np.array([-1.,0.]),EAST:np.array([1.,0.]),NORTH:np.array([0.,1.]),SOUTH:np.array([0.,-1.])}


def vectors(design,at,utm):
    out={}
    coef=np.array(design["transform"])
    for key,(a,b,c,d,side) in SEGMENTS.items():
        def project(x,y):return np.array(utm.transform(*at(*(np.r_[x,y,1]@coef))))
        tangent=project(c,d)-project(a,b)
        tangent/=np.linalg.norm(tangent)
        normal=side*np.array([-tangent[1],tangent[0]])
        out[key]=(tangent,normal)
    return out


def main():
    design=json.loads((HERE/"design-location.json").read_bytes())
    poly,at,utm=load_footprint()
    basis=vectors(design,at,utm)
    grid=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    with ZipFile(IN/"extract.zip") as z:
        river=json.loads(z.read("geometry.json"))
    node={k["id"]:np.array(utm.transform(k["lon"],k["lat"])) for k in river["nodes"]}
    channels={e["id"]:[e["up"],e["down"]] for e in river["elements"]}
    y,x=np.indices((grid["ny"],grid["nx"]))
    bed=np.array(grid["bed"],dtype=float).reshape(x.shape)
    lon=grid["lon0"]+(x+.5)*grid["dx"]/KX
    lat=grid["lat0"]+(y+.5)*grid["dx"]/KY
    east,north=utm.transform(lon,lat)
    valid=np.isfinite(bed)
    banks={WEST:valid&~np.roll(valid,1,axis=1),EAST:valid&~np.roll(valid,-1,axis=1),
           SOUTH:valid&~np.roll(valid,1,axis=0),NORTH:valid&~np.roll(valid,-1,axis=0)}
    spots={}
    for name,r in design["positions"].items():
        p=np.array(r["UTM10"])
        t,n=basis[name]
        reach=CHANNEL[name]
        nearest=min(channels[reach],key=lambda k:np.linalg.norm(node[k]-p))
        options=[]
        for k,v in OUT.items():
            if v@n<=0:continue
            face=np.hypot(east+30*v[0]-p[0],north+30*v[1]-p[1])
            index=np.where(banks[k]&(bed<=1.5),face,np.inf).argmin()
            options.append((face.flat[index],k,int(index)))
        dist,k,j=min(options)
        center=np.array([east.flat[j],north.flat[j]])
        v=center+30*OUT[k]-p
        contacts=min(r["contacts_m"].values())
        items=spots[name]=dict(channel=reach,node=nearest,side=k,cell=j,face_distance_m=dist,
             center_distance_m=np.linalg.norm(center-p),along_m=v@t,normal_m=v@n,bed_m=bed.flat[j],
             dot_outward=n@OUT[k],node_m=np.linalg.norm(center-node[nearest]),
             contact_m=contacts,nearest_rim_m=min(r["rim_offsets_m"]),nearest_north_m=min(r["north_offsets_m"]),
             xy=center.tolist(),lon=lon.flat[j],lat=lat.flat[j])
        print(name,k,j,nearest,{n:round(float(items[n]),1) for n in
             ("face_distance_m","along_m","normal_m","node_m","dot_outward","nearest_rim_m","nearest_north_m")})
    save("design-snap.json",dict(spots=spots,distinct=len(set(p["cell"] for p in spots.values())),
         active=valid.sum(),along_reference="left to right in design",normal_reference="positive outward"))


if __name__=="__main__":
    main()
