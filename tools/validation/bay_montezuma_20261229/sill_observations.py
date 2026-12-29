"""Measured side-water fraction and its published ranges, 4TU RF4 figure 9."""
import io
import json
import tarfile

import pypdf
from sill_files import WORK,HERE,save,sha

LABELS=[a+n for a in "ABCD" for n in "12"]


def extract():
    receipt=json.loads((HERE/"sill-figures.json").read_bytes())
    tar=WORK/receipt["name"]
    assert sha(tar)==receipt["sha256"]
    with tarfile.open(tar) as f:
        member=f.getmember("figures/Qside_crosssection_line_rgb.pdf")
        assert member.size==12606
        content=f.extractfile(member).read()
    page=pypdf.PdfReader(io.BytesIO(content)).pages[0]
    text=page.extract_text().splitlines()
    assert text[-8:]==LABELS and "0.3 0.4 0.5 0.6 0.7" in text
    assert all(x in text for x in ("0","0.1","0.2","0.3","0.4"))
    source=page.get_contents().get_data().decode("latin1").splitlines()
    # Axis box in the common page coordinates, as checked by inspection.
    def pair(row):return tuple(map(float,row.split()[:2]))
    assert max(abs(a-b) for i,p in enumerate([(45,187),(291,187),(291,17),(45,17)])
               for a,b in zip(pair(source[i+27]),p))<.0001
    def x(v):return .3+(v-45)*(.7-.3)/(291-45)
    def y(v):return (187-v)*.4/(187-17)
    bars=[]
    pts=[]
    for j,line in enumerate(source):
        if line=="0 0.4471 0.7412 RG":
            a,b=pair(source[j+7])
            c,d=pair(source[j+8])
            if a==c:
                assert b>d
                bars.append((a,b,d))
            else:assert b==d
        if line=="0 0.4471 0.7412 rg":
            vals=source[j-1].split()
            assert vals[-1]=="cm" and vals[1:3]==["0","0"]
            pts.append((float(vals[4])/float(vals[0]),float(vals[5])/float(vals[3])))
    assert len(pts)==len(bars)==8
    results={}
    for case,(a,b),(c,d,e) in zip(LABELS,pts,bars):
        assert abs(a-c)<.0001 and e<b<d
        results[case]=dict(area_ratio=x(a),fraction=y(b),closure_range=[y(d),y(e)])
        print(case,"A/A0 = %.4f, share %.2f%% (%.2f to %.2f)"%(x(a),y(b)*100,y(d)*100,y(e)*100))
    return results


if __name__=="__main__":
    save("sill-observations.json",dict(source="de Ruijsscher et al. 2019, Fig. 9. 4TU RF4 CC BY 4.0",
         doi="10.4121/uuid:28c4754b-d749-4060-b73d-1e971558bf00",
         method="Published acoustic profile integrals. Ranges from discharge closure, not probability limits.",
         downstream_x_m=12.0,cases=extract()))
