"""Ablations of the registered Delft characteristic and mixing experiments.

Use the recorded departure generator first. Keep both earlier libraries and
their outputs intact. Kernel numbers 20-23 start from fixed profiles in x.
Numbers 24-27 add momentum advection in both directions. 28 changes only
the interpolation of a moving velocity profile.
"""

import hashlib
import json
import subprocess

from departure_build import BASE, WORK

HERMITE = r"""
               auto layer=[&](int p) {
                 double left=velocity[p],right=velocity[p+1];
                 double slope=right-left;
                 double m0=iz>0 ? minmod(slope,left-velocity[p-1]) : 0.;
                 double m1=iz+2<k ? minmod(slope,velocity[p+2]-right) : 0.;
                 double value=left+az*(m0+az*(3*slope-2*m0-m1+az*(m0+m1-2*slope)));
                 return clamp(value,min(left,right),max(left,right));
               };
               if(mode==28){vl=layer(b0);vr=layer(b1);}
"""


def build():
    start = WORK / "convective.cpp"
    proof = json.loads((BASE / "departure-build.json").read_text())
    assert hashlib.sha256(start.read_bytes()).hexdigest() == proof["extension"]
    src = start.read_text()

    def replace(a, b):
        nonlocal src
        assert src.count(a) == 1, a
        src = src.replace(a, b)

    replace(
        "const bool moving=(mode>=10 && mode<=13);",
        """const bool moving=(mode>=10 && mode<=13) || (mode>=24 && mode<=28);
  const int profile_rule=(mode>=20 && mode<=27) ? (mode-20)%4 : -1;""",
    )
    replace(
        "const int arm=moving ? 6 : mode;",
        "const int arm=(moving || profile_rule>=0) ? 6 : mode;",
    )
    replace(
        "advected=(1.-ax)*vl+ax*vr;",
        HERMITE + "               advected=(1.-ax)*vl+ax*vr;",
    )
    replace(
        "viscosity=.0001+base*square(f);",
        """// The mean of 6*s*(1-s) over k-1 internal faces is (k+1)/k.
               double dj=z*ds;
               double norm=6*dj*(1.-dj)*k/(k+1.);
               double mix0=base*square(f);
               viscosity=.0001+mix0*(profile_rule==0 ? norm : 1.);""",
    )
    replace(
        "km=.00001+viscosity*f;",
        """km=.00001+(profile_rule==1 ? .0001+mix0*norm : viscosity)*f;""",
    )
    replace(
        "double eq=sqrt(G)*abs(q[j]/H)/C;",
        """double bulk=q[j]/H, local=velocity[(j+1)*k-1];
            double speed=abs(bulk);
            if(profile_rule==2)speed=abs(local/shape[k-1]);
            if(profile_rule==3)speed=sqrt(.5*(square(local)+square(bulk)));
            double eq=sqrt(G)*speed/C;""",
    )
    out = WORK / "surface.cpp"
    out.write_text(src)
    subprocess.run(
        [*proof["flags"], str(out), "-o", str(WORK / "surface.so")], check=True
    )
    proof["surface"] = hashlib.sha256(out.read_bytes()).hexdigest()
    (BASE / "surface-build.json").write_text(json.dumps(proof, indent=2) + "\n")


if __name__ == "__main__":
    build()
