"""Inspect only left-hand experimental markers in the original raster charts."""
import json
from math import ceil

import numpy as np
import pypdf
from scipy import ndimage

from delft_files import BASE
from marsh import HERE,sha


def charts(name,number,indices):
    p=BASE/(name+".pdf")
    assert sha(p)==json.loads((HERE/"delft-files.json").read_bytes())[name]["sha256"]
    doc=pypdf.PdfReader(p)
    page=doc.pages[number-1]
    items=page.images
    for im in items:
        tag=im.name.split(".")[0]
        if tag not in indices:continue
        rgb=im.image.convert("RGB")
        out=BASE/(tag+".png")
        rgb.save(out)
        print(tag,rgb.size)
        if name=="second":continue
        # Numerical components are candidates, not assigned stations.
        a=np.asarray(rgb)
        ink=(a.max(axis=-1)<57)
        label,n=ndimage.label(ink,np.ones((3,3),dtype=int))
        records=[]
        for k,(y,x) in enumerate(ndimage.find_objects(label),1):
            if x.stop-x.start>16 or y.stop-y.start>16:continue
            points=label[y,x]==k
            if points.sum()<35:continue
            iy,ix=np.where(points)
            records.append([int(points.sum()),float(ix.mean()+x.start),float(iy.mean()+y.start),
                            x.start,x.stop,y.start,y.stop])
        print(tag,sorted(records,reverse=True)[:15])
        out.with_suffix(".json").write_text(json.dumps(records))


if __name__=="__main__":
    charts("proceedings",20,["Im0","Im1","Im2"])
    charts("second",4,["Image63","Image64"])
