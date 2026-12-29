"""Generate a removable extension of the frozen Delft momentum kernel.

The earlier calculation does not advect velocity. Preserve its solve, tracer
balance and exact face-flow constraint. Add an explicit departure point only
for velocity, using prescribed-face depths and previous layer velocities.
"""

import hashlib
import json
import os
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
WORK = Path(os.environ["SCR"])
PREP = r"""
      // H times the relative sigma flux, positive down, at each layer midpoint.
      // Integrated anomaly is zero at the top and bottom. Thus the spatial
      // derivative has no normal flux through the free surface or bed.
      if (moving) {
        for (int j=0;j<=n;j++) {
          double H=.5*(h[max(0,j-1)]+h[min(n-1,j)]);
          double average=0;
          for(int z=0;z<k;z++)average+=velocity[j*k+z]*ds;
          double upper=0;
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double change=H*ds*(velocity[a]-average);
            integral[a]=upper+.5*change;
            upper+=change;
          }
          if(abs(upper)>1.e-9)return -11;
        }
      }
"""
DEPART = r"""
             // First-order departure in x and relative depth. Linear, bounded
             // interpolation of the previous velocity, with endpoint extension.
             double advected=velocity[a];
             if(moving){
               int jl=max(0,j-1), jr=min(n,j+1);
               double w=-(integral[jr*k+z]-integral[jl*k+z])/((jr-jl)*dx*H);
               double interval=mode==13 ? -trial : trial;
               double x=clamp(j-(mode==12 ? 0. : velocity[a]*interval/dx),0.,double(n));
               double depth=clamp(z-(mode==11 ? 0. : w*interval/ds),0.,double(k-1));
               int il=min(int(x),n-1), iz=min(int(depth),k-2);
               double ax=x-il, az=depth-iz;
               int b0=il*k+iz, b1=b0+k;
               double vl=(1.-az)*velocity[b0]+az*velocity[b0+1];
               double vr=(1.-az)*velocity[b1]+az*velocity[b1+1];
               advected=(1.-ax)*vl+ax*vr;
             }
             double diag=1+r+s,rhs=advected+timescale*forcing,b=1;
"""


def build():
    p = BASE / "momentum.cpp"
    v = p.read_text()

    def change(old, new):
        nonlocal v
        assert v.count(old) == 1
        v = v.replace(old, new)

    change("int arm,int second,", "int mode,int second,")
    change(
        "int N=n*k;",
        """int N=n*k;
  const bool moving=(mode>=10 && mode<=13);
  const int arm=moving ? 6 : mode;
  vector<double> integral(N+k);""",
    )
    change("      while(left_time>1e-6){", "      while(left_time>1e-6){" + PREP)
    change(
        "             double diag=1+r+s,rhs=velocity[a]+timescale*forcing,b=1;", DEPART
    )
    # Keep the previous file and library intact. Build only within scratch.
    out = WORK / "convective.cpp"
    out.write_text(v)
    opts = [
        "g++",
        "-O3",
        "-std=c++17",
        "-Wall",
        "-Wextra",
        "-pedantic",
        "-shared",
        "-fPIC",
    ]
    subprocess.run([*opts, str(out), "-o", str(WORK / "convective.so")], check=True)
    return dict(
        flags=opts,
        base=hashlib.sha256(p.read_bytes()).hexdigest(),
        extension=hashlib.sha256(out.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    (BASE / "departure-build.json").write_text(json.dumps(build(), indent=2) + "\n")
