// Layer balances for a prismatic tide. x increases inland. z increases from
// the surface to the bed. Bulk discharge is prescribed by the hydraulic run.
#include <algorithm>
#include <array>
#include <cmath>
#include <numeric>
#include <vector>
using namespace std;
namespace {
constexpr int maxlayers=32;
constexpr double G=9.81;
using Layer=array<double,maxlayers>;
double square(double x){return x*x;}
double minmod(double a,double b){
  return a*b>0 ? copysign(min(abs(a),abs(b)),a) : 0.;
}
// Integrate the hydrostatic difference between columns, then integrate the
// vertical stress twice with zero surface stress and a stationary bed.
// Remove the depth-mean induced transport with a compensating pressure head.
void pressure(int k,double mult,const double* left,const double* right,Layer& u){
   double ds=1./k,area=0,stress=0,velocity=0;
   Layer tau,incr;
   for(int z=0;z<k;z++){
      double d=left[z]-right[z];
      incr[z]=ds*(.5*stress+ds*area/3+ds*ds*d/8);
      tau[z]=stress+.5*ds*area+ds*ds*d/6;
      stress+=ds*(area+.5*ds*d);
      area+=ds*d;
   }
   for(int z=k-1;z>=0;z--){
      // Bottom-boundary velocity is zero.
      u[z]=mult*(velocity+incr[z]);
      velocity+=ds*tau[z];
   }
}
double toe(const vector<double>&c,double dx,double cut){
   int i=0,n=int(c.size());
   while(i<n && c[i]>=cut)++i;
   if(i==n)return dx*n;
   if(i==0)return 0.;
   return dx*(i-.5+(c[i-1]-cut)/(c[i-1]-c[i]));
}
}
// arms: 0 uniform, 1 velocity shear without buoyancy, 2 fixed RMS, 3 tank
// distortion, 4 local stress memory, 5 uniform vertical density in pressure,
// 6 through-flow shear reversed, 7 offshore-only hydrostatic forcing removed.
// State is salt normalized by sea concentration.
extern "C" int exchange(int n,int ns,int k,int periods,int arm,int second,
 double dx,double period,double C,double d,double cutoff,double sea,
 const double* start,const double* discharge,double* trace,double* stats,double* profile){
  if(k<2||k>maxlayers)return -1;
  int N=n*k;
  const double ds=1./k;
  const double dt=period/ns, distortion=arm>=3?1./sqrt(10.):1.;
  vector<double> h(n),rms(n+1),stress(n+1),visc(n+1),
   c(N),old(N),mean(n),bed(n),top(n),hf(N+k),vf(N),flows(N+k),grad(N),cur(N);
  Layer shape,external;
  external.fill(sea);
  double sum=0;
  for(int z=0;z<k;z++){
    shape[z]=1.5*(1.-square((z+.5)*ds)-ds*ds/12.);
    sum+=shape[z];
  }
  if(abs(sum/k-1)>1e-12)return -2;
  for(int i=0;i<ns;i++){
    for(int j=0;j<=n;j++){
      double v=discharge[i*(n+1)+j]/start[min(j,n-1)];
      rms[j]+=v*v/ns;
    }
  }
  for(int j=0;j<=n;j++)stress[j]=rms[j]=sqrt(G*rms[j])/C;
  double cmax=0,cmin=1,massres=0,qmis=0,edge=0,maxc=0,maxdz=0;
  int substeps=0;
  for(int l=0;l<periods;l++){
    old=c;
    copy(start,start+n,h.begin());
    double lo=dx*n,hi=0,loB=lo,hiB=0,loT=lo,hiT=0,net=0,
      in=0,out=0,counter=0,mass0=0;
    for(int j=0;j<n;j++)for(int z=0;z<k;z++)mass0+=dx*ds*h[j]*c[j*k+z];
    for(int i=0;i<ns;i++){
      const double* q=discharge+i*(n+1);
      double left_time=dt;
      while(left_time>1e-6){
        double high=0;
        for(int j=0;j<=n;j++){
          int jp=min(j,n-1),jm=max(j-1,0);
          double H=.5*(h[jp]+h[jm]);
          double U=q[j]/H;
          double vm=arm==4?stress[j]:rms[j];
          double K=H*vm*distortion/15;
          visc[j]=K;
          Layer shear;
          if(j==n||arm<=1||(arm==7&&j==0))shear.fill(0.);
          else{
            double fac=G*d*H*H*H/(K*dx)*(j?1.:2.);
            const double* a=j?&c[(j-1)*k]:external.data();
            if(arm==5){
              double gr=0;
              for(int z=0;z<k;z++)gr+=(a[z]-c[j*k+z])*ds;
              for(int z=0;z<k;z++){
                auto F=[](double y){return y-y*y*y*y*.25;};
                shear[z]=fac*gr*(F((z+1)*ds)-F(z*ds))*k/6.;
              }
            }else pressure(k,fac,a,&c[j*k],shear);
          }
          double avg=accumulate(shear.begin(),shear.begin()+k,0.)*ds;
          double cap=.5*sqrt(G*d*H),extreme=0;
          for(int z=0;z<k;z++){
            shear[z]-=avg*shape[z];
            extreme=max(extreme,abs(shear[z]));
          }
          double m=extreme>cap?cap/extreme:1.;
          double check=0;
          for(int z=0;z<k;z++){
             double v=U*(arm==0?1.:shape[arm==6?k-1-z:z])+m*shear[z];
             flows[j*k+z]=v*H*ds;
             check+=flows[j*k+z];
          }
          qmis=max(qmis,abs(check-q[j]));
        }
        for(int j=0;j<n;j++){
          double above=0,dh=ds*(q[j]-q[j+1]);
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double below=above+flows[a]-flows[a+k]-dh;
            if(z==k-1){
              qmis=max(qmis,abs(below));
              below=0;
            }
            double outflow=max(0.,flows[a+k])+max(0.,-flows[a])+max(0.,below)+max(0.,-above);
            high=max(high,outflow/(dx*h[j]*ds));
            vf[a]=below;
            above=below;
            if(second && j>0 && j<n-1)grad[a]=minmod(c[a]-c[a-k],c[a+k]-c[a]);
          }
        }
        double step=min(left_time,.38/(high+1.e-15));
        if(step<1.e-4 && step<left_time)return -3;
        maxc=max(maxc,high*step);
        left_time-=step;
        substeps++;
        double b=step/dx;
        for(int j=0;j<=n;j++){
          if(arm==4){
            double H=h[min(n-1,j)];
            double eq=sqrt(G)*abs(q[j]/H)/C;
            // Relax over one vertical mixing time. A vanishing equilibrium
            // cannot erase the existing eddy velocity during the same step.
            double rate=distortion*max(stress[j],eq)/H;
            stress[j]+=(eq-stress[j])*(1-exp(-step*rate));
          }
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double u=flows[a],s=0;
            if(j==0 && u>0)s=sea;
            else if(j==n && u<=0)s=0;
            else {
              int w=u>0?a-k:a;
              double cf=abs(u)*b*k/h[w/k];
              s=c[w]+copysign(.5,u)*(1-cf)*grad[w];
            }
            hf[a]=s*u;
            if(j==0){
              net+=step*hf[a];
              in+=step*max(hf[a],0.);
              out+=step*max(-hf[a],0.);
              if(q[0]<0)counter+=step*max(0.,hf[a]);
            }
            if(j==n)net-=step*hf[a];
          }
        }
        for(int j=0;j<n;j++){
          double before=h[j],after=before+b*(q[j]-q[j+1]),above=0;
          double mix=step*.5*(visc[j]+visc[j+1])/square(after*ds);
          // Implicit vertical diffusion with no flux through bed or surface.
          Layer factors;
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double below=vf[a]*(vf[a]>=0 ? c[a] : c[a+1]);
            double rhs=(before*c[a]+k*b*(hf[a]-hf[a+k]+above-below))/after;
            above=below;
            double diag=1+(z>0?mix:0)+(z<k-1?mix:0);
            if(z>0){
               diag-=mix*factors[z-1];
               rhs+=mix*cur[a-1];
            }
            cur[a]=rhs/diag;
            factors[z]=mix/diag;
          }
          double m=0;
          for(int z=k-1;z>=0;z--){
            int a=j*k+z;
            c[a]=cur[a]+(z<k-1?factors[z]*c[a+1]:0.);
            m+=ds*c[a];
            if(!(c[a]>=-1e-9 && c[a]<=1.000000001))return -4;
            cmin=min(cmin,c[a]);cmax=max(cmax,c[a]);
          }
          h[j]=after;
          mean[j]=m;top[j]=c[j*k];bed[j]=c[j*k+k-1];
          maxdz=max(maxdz,bed[j]-top[j]);
        }
      }
      double v=toe(mean,dx,cutoff),b=toe(bed,dx,cutoff),t=toe(top,dx,cutoff);
      lo=min(lo,v);hi=max(hi,v);loB=min(loB,b);hiB=max(hiB,b);loT=min(loT,t);hiT=max(hiT,t);
      edge=max(edge,bed.back());
    }
    double err=0,change=-mass0;
    for(int j=0;j<n;j++){
      if(abs(h[j]-start[j])>1.e-7)return -5;
      change+=mean[j]*h[j]*dx;
      for(int z=0;z<k;z++)err=max(err,abs(c[j*k+z]-old[j*k+z]));
    }
    massres=max(massres,abs(change-net));
    double fields[]={lo,hi,loB,hiB,loT,hiT,in,out,counter,err,change};
    copy(fields,fields+11,trace+11*l);
    if((l>=15 && err<1e-6)||l==periods-1){
      double meta[]={cmin,cmax,massres,qmis,edge,maxc,maxdz,double(substeps)};
      copy(meta,meta+8,stats);
      copy(c.begin(),c.end(),profile);
      return l+1;
    }
  }
  return -6;
}

