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
 double dx,double period,double C,double d,double cutoff,double sea,double prism,int tail,int layered,int boxes,double turn,
 const double* start,const double* discharge,double* trace,double* stats,double* profile,double* arrivals){
  if(k<2||k>maxlayers)return -1;
  int N=n*k;
  const double ds=1./k;
  const double dt=period/ns, distortion=(arm>=3&&arm!=5)?1./sqrt(10.):1.;
  vector<double> h(n),rms(n+1),stress(n+1),velocity(N+k),candidate(N+k),eddy(N+k),
   c(N),old(N),mean(n),bed(n),top(n),hf(N+k),vf(N),flows(N+k),grad(N),cur(N);
  // Tag the salt already inside the channel at equilibrium. The tag is
  // carried by the same signed salt flux as its donor, including the
  // limiter, and diffuses with the same implicit vertical operator.
  vector<double> tag(N),ft(N+k),tagrhs(N);
  Layer shape;
  if(boxes<1||prism<=0||(!layered && boxes!=1)||k%2||turn<0)return -19;
  const double dv=prism*ds/boxes;
  vector<double> external(boxes*k,sea),extTag(boxes*k),uoff((boxes+1)*k),
                 downoff(boxes*k),axial((boxes+1)*k);
  int release=-1;
  double initial=0,balance=0,reservoir=0,tagged_exchange=0;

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
  for(int l=0;l<periods+tail;l++){
    old=c;
    auto was=external;
    double entry=0,exit=0,netsea=0,tagsea=0,tag0=0;
    double outside0=0,outtag0=0;
    for(int z=0;z<boxes*k;z++){outside0+=dv*external[z];outtag0+=dv*extTag[z];}
    for(int a=0;a<N;a++)tag0+=dx*ds*start[a/k]*tag[a];
    copy(start,start+n,h.begin());
    auto v0=velocity;
    auto s0=stress;
    double lo=dx*n,hi=0,loB=lo,hiB=0,loT=lo,hiT=0,net=0,
      in=0,out=0,counter=0,mass0=0;
    for(int j=0;j<n;j++)for(int z=0;z<k;z++)mass0+=dx*ds*h[j]*c[j*k+z];
    for(int i=0;i<ns;i++){
      const double* q=discharge+i*(n+1);
      double left_time=dt;
      while(left_time>1e-6){
        double trial=left_time;
        for(;;){
        double high=0;
        for(int j=0;j<=n;j++){
          int jp=min(j,n-1),jm=max(j-1,0);
          double H=.5*(h[jp]+h[jm]);
          double U=q[j]/H;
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
             flows[a]=candidate[a]*hx;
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
        // Outside compartments run from 0 at the near mouth to boxes-1
        // offshore. Positive axial flux travels towards the channel.
        if(layered==0) {
          double entering=0;
          for(int z=0;z<k;z++)entering+=max(0.,flows[z]);
          high=max(high,(entering+max(0.,-q[0]))/prism);
        } else {
          for(int z=0;z<k;z++){
            double far=flows[z];
            if(layered==2)far=q[0]*ds;
            if(layered==3)far=((2*z>=k)==(q[0]>0))?2*ds*q[0]:0.;
            for(int j=0;j<=boxes;j++)uoff[j*k+z]=flows[z]+(far-flows[z])*j/boxes;
          }
          for(int j=0;j<boxes;j++){
            double above=0;
            for(int z=0;z<k;z++){
              int a=j*k+z;
              double below=above+uoff[a+k]-uoff[a];
              if(z==k-1){qmis=max(qmis,abs(below));below=0;}
              downoff[a]=below;
              double loss=max(0.,uoff[a])+max(0.,-uoff[a+k])+max(0.,-above)+max(0.,below);
              high=max(high,loss/dv);
              above=below;
            }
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
            if(j==0 && u>0)s=external[z];
            else if(j==n && u<=0)s=0;
            else {
              int w=u>0?a-k:a;
              double cf=abs(u)*b*k/h[w/k];
              s=c[w]+copysign(.5,u)*(1-cf)*grad[w];
            }
            hf[a]=s*u;
            if(release>=0){
              int w=u>0?a-k:a;
              if(j==0 && u>0)ft[a]=extTag[z]*u;
              else if(j==n && u<=0)ft[a]=0.;
              else ft[a]=c[w]>1.e-25 ? hf[a]*tag[w]/c[w] : 0.;
              if(j==0){
                entry+=step*max(0.,ft[a]);
                exit+=step*max(0.,-ft[a]);
                double* saved=arrivals+(((l-release)*ns+i)*k+z)*4;
                saved[0]+=step*max(hf[a],0.);
                saved[1]+=step*max(-hf[a],0.);
                saved[2]+=step*max(ft[a],0.);
                saved[3]+=step*max(-ft[a],0.);
              }
            }
            if(j==0){
              net+=step*hf[a];
              in+=step*max(hf[a],0.);
              out+=step*max(-hf[a],0.);
              if(q[0]<0)counter+=step*max(0.,hf[a]);
            }
            if(j==n)net-=step*hf[a];
          }
        }
        // Conservative donor flux in the offshore cells. Split transverse
        // replacement exactly over a step. Account for every tag leaving.
        const double renewal=-expm1(-step*turn/period);
        if(layered==0) {
          double F=0,Ft=0,Q=0;
          for(int z=0;z<k;z++){F+=hf[z];Ft+=ft[z];Q+=flows[z];}
          double atsea=max(Q,0.)*sea+min(Q,0.)*external[0];
          double marker=min(Q,0.)*extTag[0];
          double state=external[0]+step*(atsea-F)/prism;
          double tagstate=extTag[0]+step*(marker-Ft)/prism;
          netsea+=step*atsea+prism*renewal*(sea-state);
          tagsea+=step*marker-prism*renewal*tagstate;
          fill(external.begin(),external.end(),state+renewal*(sea-state));
          fill(extTag.begin(),extTag.end(),tagstate*(1-renewal));
        } else {
          for(int t=0;t<2;t++){
            auto &s=t?extTag:external;
            double marine=t?0.:sea;
            double &netfar=t?tagsea:netsea;
            for(int j=0;j<=boxes;j++)for(int z=0;z<k;z++){
              int a=j*k+z;
              double u=uoff[a];
              if(j==0)axial[a]=t?ft[z]:hf[z];
              else axial[a]=u*(u>=0?(j==boxes?marine:s[a]):s[a-k]);
              if(j==boxes)netfar+=step*axial[a];
            }
            for(int j=0;j<boxes;j++){
              double above=0;
              for(int z=0;z<k;z++){
                int a=j*k+z;
                double below=downoff[a]*(downoff[a]>=0?s[a]:s[a+1]);
                double pre=s[a]+step*(axial[a+k]-axial[a]+above-below)/dv;
                above=below;
                s[a]=pre+renewal*(marine-pre);
                netfar+=dv*renewal*(marine-pre);
              }
            }
          }
        }
        for(int a=0;a<k*boxes;a++){
          if(!(external[a]>=-1e-8 && external[a]<=1.00000001 &&
                extTag[a]>=-1e-8 && extTag[a]<=external[a]+1.e-8))return -11;
        }
        for(int j=0;j<n;j++){
          double prevTag=0;
          double before=h[j],after=before+b*(q[j]-q[j+1]),above=0;
          double scale=.5*step/square(after*ds);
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
            if(release>=0){
              double bottom=vf[a]*(vf[a]>=0?tag[a]:tag[a+1]);
              double q=(before*tag[a]+k*b*(ft[a]-ft[a+k]+prevTag-bottom))/after;
              prevTag=bottom;
              tagrhs[a]=(q+(z?mix*tagrhs[a-1]:0.))/diag;
            }
            factors[z]=down/diag;
          }
          double m=0;
          for(int z=k-1;z>=0;z--){
            int a=j*k+z;
            c[a]=cur[a]+(z<k-1?factors[z]*c[a+1]:0.);
            m+=ds*c[a];
            if(release>=0){
              tag[a]=tagrhs[a]+(z<k-1?factors[z]*tag[a+1]:0.);
              if(!(tag[a]>=-1.e-8 && tag[a]<=c[a]+1.e-8))return -12;
            }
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
    for(int z=0;z<N+k;z++)err=max(err,abs(velocity[z]-v0[z]));
    for(int z=0;z<=n;z++)err=max(err,abs(stress[z]-s0[z]));
    massres=max(massres,abs(change-net));
    double nm=0,externalC=0,externalT=0;
    for(int a=0;a<N;a++)nm+=dx*ds*h[a/k]*tag[a];
    for(int z=0;z<boxes*k;z++){
       externalC+=dv*external[z];
       externalT+=dv*extTag[z];
       err=max(err,abs(external[z]-was[z]));
    }
    if(prism>0){
       reservoir=max(reservoir,abs(change+externalC-outside0-netsea));
       tagged_exchange=max(tagged_exchange,abs(nm-tag0+externalT-outtag0-tagsea));
    }
    balance=max(balance,abs(nm-tag0+exit-entry));
    double fields[]={lo,hi,loB,hiB,loT,hiT,in,out,counter,err,change,
                     nm,entry,exit,externalC,externalT,tagsea,mass0+change};
    copy(fields,fields+18,trace+18*l);
    if(release<0 && ((l>=15 && err<1e-6)||l==periods-1)){
      release=l+1;
      initial=mass0+change;
      tag=c;
    }
    if(release>=0 && l+1==release+tail){
      double meta[]={cmin,cmax,massres,qmis,edge,maxc,maxdz,double(substeps),initial,balance,reservoir,tagged_exchange};
      copy(meta,meta+12,stats);
      copy(c.begin(),c.end(),profile);
      return release;
    }
  }
  return -6;
}

