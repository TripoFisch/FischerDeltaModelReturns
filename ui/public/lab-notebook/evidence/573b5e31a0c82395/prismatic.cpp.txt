// Unit-width tracer experiment. Face flows integrate to the exact storage
// change from the nonlinear tide run. Incoming sea water supplies a unit tracer.
// Positive x points inland. All diagnostic distances are prototype metres.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
namespace {
constexpr double g=9.81;
constexpr double pi=3.141592653589793;
double slope(double a,double b) {
  return a*b>0 ? copysign(min(abs(a),abs(b)),a) : 0.;
}
double limit(const vector<double>&a,double c,double dx){
  int i=0,n=int(a.size());
  while (i<n && a[i]>=c)i++;
  if(i==0) return 0;
  if(i==n) return n*dx;
  return dx*(i-.5+(a[i-1]-c)/(a[i-1]-a[i]));
}
}
// Equilibrium and finite-memory flux laws. K is in m^2/s, stage in m.
extern "C" int disperse(int n,int samples,int cycles,int variant,double dx,
 double period,double C,double width,double delta,double threshold,double mouth,
 const double* start,const double* q,double* trace,double* output){
  const double dt=period/samples, a=dt/dx;
  vector<double> h(n),t(n),s(n),gradient(n),k(n+1),f(n+1),z(n),
  diag(n),mem(n),orient(n),osc(n),prior(n);
  for(int i=0;i<samples;i++){
    for(int j=1;j<n;j++){
      double v=q[i*(n+1)+j]/start[j];
      osc[j]+=v*v/samples;
    }
  }
  for(double&v:osc)v=sqrt(v);
  double budget=0,lo=0,hi=0,maxCfl=0,edge=0;
  for(int turn=0;turn<cycles;turn++){
    prior=s;
    copy(start,start+n,h.begin());
    double mn=n*dx,mx=0,enter=0,change=0;
    for(int j=0;j<n;j++)change-=s[j]*h[j]*dx;
    for(int i=0;i<samples;i++){
      const double* r=q+i*(n+1);
      f[0]=r[0]*(r[0]>0?mouth:s[0]);f[n]=0;
      enter+=dt*f[0];
      for(int j=1;j<n-1;j++)gradient[j]=slope(s[j]-s[j-1],s[j+1]-s[j]);
      for(int j=1;j<n;j++){
        double H=.5*(h[j]+h[j-1]);
        double U=r[j]/H;
        int d=r[j]>0?j-1:j;
        double CFL=abs(r[j])*a/h[d];
        maxCfl=max(maxCfl,CFL);
        if(!(CFL<.85))return -1;
        f[j]=r[j]*(s[d]+copysign(.5,r[j])*(1.-CFL)*gradient[d]);
        // Fischer 1979, chapter 5. u* = sqrt(g)|U|/C on a Chezy reach.
        double D=.011*abs(U)*C*width*width/(H*sqrt(g));
        if(variant==0)D=0;
        if(variant==2)D*=pow(.1,1.5); // Restore laboratory proportions.
        if(variant>=3){
          double stress=sqrt(g)*osc[j]/C;
          double tau=width*width/(4*pi*pi*.23*H*stress);
          double gain=1-exp(-dt/tau);
          mem[j]+=gain*(U-mem[j]);
          double phase=.011*width*width/(H*stress);
          D=phase*max(0.,mem[j]*U);
          if(variant>=4){
            // Quasi-steady shear in a no-slip column with free surface stress.
            // Depth-integrals of the two zero-mean velocity modes are
            // (y-y^3)/2 and 2 y^4 - 3 y^3 + y, where y is depth fraction.
            double viscosity=H*stress/15.;
            double buoy=g*delta*(s[j-1]-s[j])*H*H*H/(dx*48*viscosity);
            double cap=sqrt(g*delta*H)*.5;
            double duration=H*H/(pi*pi*viscosity);
            double tikh=1-exp(-dt/duration);
            orient[j]+=tikh*(clamp(buoy,-cap,cap)-orient[j]);
            double e=orient[j];
            double vert=H*H/viscosity*(2./105.*U*U-19./420.*e*U+19./630.*e*e);
            if(variant==4)D=vert;
            if(variant==5)D+=vert;
            if(variant==6)D=vert+phase*osc[j]*osc[j]/(1+pow(2*pi*tau/period,2));
            if(variant==7)D=phase*osc[j]*osc[j]/(1+pow(2*pi*tau/period,2));
          }
        }
        k[j]=H*a*D/dx;
      }
      // Conservative advection followed by an implicit diffusion step on
      // updated volumes. Open tracer at inflow only. Zero boundary diffusion.
      for(int j=0;j<n;j++){
        t[j]=h[j]*s[j]+a*(f[j]-f[j+1]);
        h[j]+=a*(r[j]-r[j+1]);
        if(!(h[j]>0))return -2;
        double b=h[j]+k[j]+k[j+1];
        if(j){
          b-=k[j]*z[j-1];
          t[j]+=k[j]*t[j-1];
        }
        z[j]=k[j+1]/b;
        t[j]/=b;
      }
      for(int j=n-1;j>=0;j--){
        s[j]=t[j]+(j<n-1?z[j]*s[j+1]:0.);
        if(!(s[j]>-1.e-9 && s[j]<=1.000000001))return -3;
        lo=min(lo,s[j]);hi=max(hi,s[j]);
      }
      edge=max(edge,s.back());
      double L=limit(s,threshold,dx);
      mn=min(L,mn);mx=max(L,mx);
    }
    double err=0.;
    for(int j=0;j<n;j++){
      change+=h[j]*s[j]*dx;
      err=max(err,abs(s[j]-prior[j]));
    }
    budget=max(budget,abs(change-enter));
    trace[turn*4]=mn;trace[turn*4+1]=mx;trace[turn*4+2]=err;trace[turn*4+3]=change;
    output[0]=lo;output[1]=hi;output[2]=budget;output[3]=edge;output[4]=maxCfl;
    if(turn>=15 && err<1e-6)return turn+1;
  }
  return cycles;
}

