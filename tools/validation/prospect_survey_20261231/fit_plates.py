"""Register the permit to the independently retrieved, georeferenced NAIP source."""
from io import BytesIO
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from PIL import Image
import pypdf
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.signal import correlate
from aerial import FRAME,SIZE

PERMIT = "dcbca0f2a9bd48a007142633d2765868890f649b4efe0b750b23fc28fd03f8eb"
PHOTO = "2fbfec6fdbe971dd6de329aa55542d0baa0e63fa669b25229ae1ea01e967306c"
# x, y in the permit. Exclude planned works and labels.
FIT = {"harbor_head":(879,60), "upper_fork":(1155,86),
       "far_east_curve":(1129,128), "east_farm":(1058,206),
       "northeast_levee":(961,164), "upper_channel":(919,266),
       "high_bend":(1005,393), "farm_plot":(1056,513),
       "outer_bend":(956,535), "middle_house":(994,641),
       "west_channel":(577,356), "ship_bank":(539,508),
       "marsh":(407,665), "west_pond":(414,872),
       "box_road":(736,1050), "farm_roof":(690,1154),
       "south_fields":(634,1290), "south_bank":(541,1343),
       "south_plot":(473,1470), "confluence":(397,1469)}
CHECK = {"harbor_float":(879,120), "eastern_tip":(1027,435),
         "central_bend":(968,674), "east_road":(749,1210),
         "south_turn":(652,1200), "south_tip":(420,1411)}
BREACH = {"north":(716,965), "south":(562,1191), "internal":(580,1006)}


def planes(folder):
    permit = (folder/"permit.pdf").read_bytes()
    assert hashlib.sha256(permit).hexdigest()==PERMIT
    pages = pypdf.PdfReader(BytesIO(permit)).pages
    frame = pages[41]["/Resources"]["/XObject"]["/Image14"].get_data()
    photo = (folder/"wildlife.jpg").read_bytes()
    assert hashlib.sha256(photo).hexdigest()==PHOTO
    result = []
    for blob,size in ((frame,(1238,1724)),(photo,SIZE)):
        x = Image.open(BytesIO(blob))
        assert x.format=="JPEG" and x.size==size
        result.append(np.array(x.convert("L"),dtype=float))
    return result


def point(fig, raster, xy):
    scale = 1000/(210*5)
    shift = np.array([-50.,58.])
    x,y = start = np.rint(scale*np.array(xy)+shift).astype(int)
    u,v = np.meshgrid(np.arange(-24,25),np.arange(-24,25))
    crop = map_coordinates(fig,[xy[1]+v/scale,xy[0]+u/scale],order=1)
    tile = raster[y-44:y+45,x-44:x+45]
    assert tile.shape==(89,89)
    kernel = np.ones_like(crop)
    sub = crop-crop.mean()
    total = correlate(tile,kernel,mode="valid")
    energy = correlate(tile*tile,kernel,mode="valid")-total**2/kernel.size
    score = correlate(tile,sub,mode="valid")/np.sqrt(np.maximum(energy,1.e-8)*(sub**2).sum())
    iy,ix = np.unravel_index(np.argmax(score),score.shape)
    return (start+[ix-20,iy-20]).tolist(),float(score[iy,ix])


def match(folder):
    fig,photo = planes(folder)
    rows = []
    for name, center in {**FIT,**CHECK}.items():
        result,score = point(fig,photo,center)
        rows.append(dict(name=name,control=name in FIT,figure=center,aerial=result,
                         correlation=score,supported=score>=.6))
    good = [r for r in rows if r["control"] and r["supported"]]
    if len(good)<4:
        return dict(points=rows,passed=False,reason="Too few matched control points")
    a = np.array([[*r["figure"],1.] for r in good])
    b = np.array([r["aerial"] for r in good])
    assert np.linalg.matrix_rank(a)==3
    model = least_squares(lambda z:(a@z.reshape(3,2)-b).ravel(),
                          np.linalg.lstsq(a,b,rcond=None)[0].ravel(),loss="soft_l1",f_scale=2.)
    assert model.success
    matrix = model.x.reshape(3,2)
    scales = np.linalg.svd(matrix[:2],compute_uv=False)*5
    scale_ok = abs(scales*210/1000-1.).max() < .03 and np.linalg.det(matrix[:2])>0
    for r in rows:
        delta = [*r["figure"],1.]@matrix - r["aerial"]
        r["error_m"] = float(np.linalg.norm(delta)*5)
    residuals = [r["error_m"] for r in rows if not r["control"] and r["supported"]]
    permit = bool(scale_ok and len(residuals)>=2 and max(residuals)<50.)
    features = {k:utm([*xy,1.]@matrix).tolist() for k,xy in BREACH.items()}
    return dict(points=rows,passed=permit,scales=scales.tolist(),matrix=matrix.tolist(),
                validated=residuals,positions=features)


def utm(px):
    return np.array([FRAME[0]+5.*(px[0]+.5),FRAME[3]-5.*(px[1]+.5)])


if __name__=="__main__":
    data = match(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(data,f,indent=2,allow_nan=False)
        f.write("\n")
