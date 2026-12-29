// Layer balances for a convergent tide, h stores area divided by mouth width. x increases inland. z increases from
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
double toe(const vector<double>&c,double dx,double cut){
   int i=0,n=int(c.size());
   while(i<n && c[i]>=cut)++i;
   if(i==n)return dx*n;
   if(i==0)return 0.;
   return dx*(i-.5+(c[i-1]-cut)/(c[i-1]-c[i]));
}
}
// Prognostic column shear forced by a prescribed tide.
extern "C" int exchange(int n,int ns,int k,int periods,int arm,int second,
 double dx,double period,double C,double d,double cutoff,double sea,
 const double* start,const double* discharge,double* trace,double* stats,double* profile,const double* widths,int kind,double tau,const double* coef,const double* store){
  if(k<2||k>maxlayers)return -1;
  int N=n*k;
  const double ds=1./k;
  const double dt=period/ns, distortion=1.;
  vector<double> coupling(n+1),upper(n),pocket(N),startp(N);
  vector<double> h(n),rms(n+1),stress(n+1),velocity(N+k),candidate(N+k),eddy(N+k),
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
    startp=pocket;
    copy(start,start+n,h.begin());
    auto v0=velocity;
    auto s0=stress;
    double lo=dx*n,hi=0,loB=lo,hiB=0,loT=lo,hiT=0,net=0,
      in=0,out=0,counter=0,mass0=0;
    for(int j=0;j<n;j++)for(int z=0;z<k;z++)mass0+=dx*ds*(h[j]*c[j*k+z]+store[j]*pocket[j*k+z]);
    for(int i=0;i<ns;i++){
      const double* q=discharge+i*(n+1);
      double left_time=dt;
      while(left_time>1e-6){
        double trial=left_time;
        for(;;){
        double high=0;
        for(int j=0;j<=n;j++){
          int jp=min(j,n-1),jm=max(j-1,0);
          double B=.5*(widths[jp]+widths[jm]);
          double S=.5*(h[jp]+h[jm]);
          double H=S/B;
          double U=q[j]/S;
          // 0 mixed, 1 no density, 2 prototype, 3 lab-corrected, 4
          // oscillating stress, 5 standard Ri response, 6 tank-scaled Ri,
          // 7 heat/salt only Ri, 8 homogeneous source, 9 near steady.
          double vm=(arm==4||arm==6)?stress[j]:rms[j];
          double K=H*vm*distortion/15.;
          double base=arm==5?.005:K;
          bool ri=(arm==5||arm==6||arm==7);
          Layer nu,factors,v,unit;
          double sf=0.;
          const double* left=j>0?&c[(j-1)*k]:external.data();
          const double* right=j<n?&c[j*k]:left;
          double hx=H*ds;
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double viscosity=base,km=base;
            if(z && ri){
               // Stable density increases downward in these coordinates.
               double dc=.5*((right[z]-right[z-1])+(left[z]-left[z-1]));
               double strat=G*d*dc/hx;
               double shear=(velocity[a]-velocity[a-1])/hx;
               double Ri=max(0.,strat)/(square(shear)+1e-10);
               double f=1/(1+5*Ri);
               viscosity=.0001+base*square(f);
               km=.00001+viscosity*f;
               if(arm==7)viscosity=base;
            }
            nu[z]=viscosity;
            eddy[a]=km;
          }
          // The baroclinic force is the integral of the horizontal
          // density difference from the surface to this layer center.
          double total=0,mu=0,meanin=0;
          for(int z=0;z<k;z++)meanin+=ds*(left[z]-right[z]);
          double timescale=arm==9?1.e7:trial;
          for(int z=0;z<k;z++){
             int a=j*k+z;
             double dz=arm==8?meanin:left[z]-right[z];
             double forcing=(arm<=1 ? 0. : G*d*hx*(sf+.5*dz)/dx*(j?1.:2.));
             sf+=dz;
             double topk=z?nu[z]:0.;
             double botk=z<k-1?nu[z+1]:2*base;
             double r=topk*timescale/square(hx),s=botk*timescale/square(hx);
             double diag=1+r+s,rhs=velocity[a]+timescale*forcing,b=1;
             if(z>0){
                diag-=r*factors[z-1];
                rhs+=r*v[z-1];
                b+=r*unit[z-1];
             }
             v[z]=rhs/diag;
             unit[z]=b/diag;
             factors[z]=s/diag;
          }
          for(int z=k-1;z>=0;z--){
             if(z<k-1){
               v[z]+=factors[z]*v[z+1];
               unit[z]+=factors[z]*unit[z+1];
             }
             total+=v[z]*ds;
             mu+=unit[z]*ds;
          }
          // Apply a uniform surface slope to meet the prescribed transport.
          double acceleration=(U-total)/mu,check=0;
          for(int z=0;z<k;z++){
             int a=j*k+z;
             candidate[a]=arm==0?U:v[z]+acceleration*unit[z];
             if(!(abs(candidate[a])<15.))return -7;
             flows[a]=candidate[a]*S*ds;
             check+=flows[a];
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
        if(trial*high<=.45){maxc=max(maxc,trial*high);break;}
        trial=.34/(high+1.e-15);
        if(!(trial>1e-4))return -8;
        }
        velocity.swap(candidate);
        double step=trial;
        if(step<1.e-4 && step<left_time)return -3;

        left_time-=step;
        substeps++;
        double b=step/dx;
        for(int j=0;j<=n;j++){
          if(arm==4||arm==6){
            int near=min(n-1,j);
            double H=h[near]/widths[near];
            double eq=sqrt(G)*abs(q[j]/h[near])/C;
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
          double scale=.5*step/square(after*ds/widths[j]);
          // Implicit vertical diffusion with no flux through bed or surface.
          Layer factors;
          for(int z=0;z<k;z++){
            int a=j*k+z;
            double below=vf[a]*(vf[a]>=0 ? c[a] : c[a+1]);
            double rhs=(before*c[a]+k*b*(hf[a]-hf[a+k]+above-below))/after;
            above=below;
            double mix=z>0?scale*(eddy[a]+eddy[a+k]):0.;
            double down=z<k-1?scale*(eddy[a+1]+eddy[a+k+1]):0.;
            double diag=1+mix+down;
            if(z>0){
               diag-=mix*factors[z-1];
               rhs+=mix*cur[a-1];
            }
            cur[a]=rhs/diag;
            factors[z]=down/diag;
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
        // Horizontal dispersion in each layer. Face conductance contains
        // the same dx and storage convention on both sides of each face.
        if(kind==1||kind==3) {
           for(int j=1;j<n;j++)
               coupling[j]=.5*(h[j-1]+h[j])*step*coef[j]/(dx*dx);
           for(int j=0;j<n;j++){
               double pivot=h[j]+coupling[j]+coupling[j+1]-(j?coupling[j]*upper[j-1]:0.);
               if(!(pivot>0.))return -21;
               upper[j]=coupling[j+1]/pivot;
               for(int z=0;z<k;z++){
                  int a=j*k+z;
                  cur[a]=(h[j]*c[a]+(j?coupling[j]*cur[a-k]:0.))/pivot;
               }
           }
           for(int j=n-1;j>=0;j--)for(int z=0;z<k;z++){
              int a=j*k+z;
              c[a]=cur[a]+(j+1==n?0.:upper[j]*c[a+k]);
           }
        }
        if(kind==2||kind==3) {
           // Each cell exchanges with an immobile, permanently wetted volume.
           // The concentration difference relaxes at exactly 1/tau.
           double fraction=-expm1(-step/tau);
           for(int j=0;j<n;j++){
               double ratio=store[j]/(h[j]+store[j]);
               for(int z=0;z<k;z++){
                   int a=j*k+z;
                   double v=(pocket[a]-c[a])*fraction;
                   c[a]+=v*ratio;
                   pocket[a]-=v*(1.-ratio);
               }
           }
        }
        if(kind) for(int j=0;j<n;j++){
           double m=0;
           for(int z=0;z<k;z++){
              int a=j*k+z;
              if(!(c[a]>=-1.e-9 && c[a]<1.000000001 && pocket[a]>=-1.e-9 && pocket[a]<1.000000001))return -20;
              cmin=min(cmin,c[a]); cmax=max(cmax,c[a]);
              m+=ds*c[a];
           }
           mean[j]=m;
           top[j]=c[j*k];
           bed[j]=c[j*k+k-1];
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
      for(int z=0;z<k;z++){
         change+=ds*dx*store[j]*pocket[j*k+z];
         err=max(err,abs(pocket[j*k+z]-startp[j*k+z]));
      }
      for(int z=0;z<k;z++)err=max(err,abs(c[j*k+z]-old[j*k+z]));
    }
    for(int z=0;z<N+k;z++)err=max(err,abs(velocity[z]-v0[z]));
    for(int z=0;z<=n;z++)err=max(err,abs(stress[z]-s0[z]));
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

