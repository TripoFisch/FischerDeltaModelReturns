// Nonlinear unit-width flume in SI prototype coordinates, x increasing inland.
// Explicit finite-volume step with slope limiting and RK2 in physical time.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
namespace {
constexpr double g=9.81;
double slope(double a,double b){
 if(a*b<=0.) return 0.;
 return copysign(min({abs(.5*(a+b)),1.5*abs(a),1.5*abs(b)}),a);
}
struct V{
 double h,q;
 V operator+(V b)const{return {h+b.h,q+b.q};}
 V operator-(V b)const{return {h-b.h,q-b.q};}
 V operator*(double a)const{return {h*a,q*a};}
 double c()const{return sqrt(g*h);}
 V flux()const{return {q,q*q/h+.5*g*h*h};}
};
V face(V a,V b){
 double r=max(abs(a.q/a.h)+a.c(),abs(b.q/b.h)+b.c());
 return (a.flux()+b.flux()+(a-b)*r)*.5;
}
}
extern "C" int cycle(int n,int samples,int sub,double dx,double period,double river,
 double H,double W,double C,double* state,double* heights,double* transport){
 const double dt=period/(samples*sub),om=2*acos(-1.)/period;
 vector<V> old(n),u(n),t(n),flux(n+1);
 for(int j=0;j<n;j++)u[j]={state[j*2],state[j*2+1]};
 for(int i=0;i<samples;i++){
    for(int j=0;j<n;j++)heights[i*n+j]=u[j].h;
    double* q=transport+i*(n+1);
    fill(q,q+n+1,0.);
    for(int k=0;k<sub;k++){
      old=u;
      for(int rk=0;rk<2;rk++){
         for(int j=1;j<n-1;j++){
            V a=u[j]-u[j-1],b=u[j+1]-u[j];
            t[j]={slope(a.h,b.h),slope(a.q,b.q)};
         }
         t[0]=(u[1]-u[0]);
         t[n-1]=(u[n-1]-u[n-2]);
         V a=u[0]-t[0]*.5;
         // Outgoing left characteristic and prescribed sea elevation.
         double h=H+W*cos(om*dt*(i*sub+k+rk));
         flux[0]=V{h,h*(a.q/a.h+2*(sqrt(g*h)-a.c()))}.flux();
         for(int j=1;j<n;j++)flux[j]=face(u[j-1]+t[j-1]*.5,u[j]-t[j]*.5);
         // Extrapolation of outgoing positive characteristic. Solve for depth.
         a=u[n-1]+t[n-1]*.5;
         double R=a.q/a.h+2*a.c();
         h=a.h;
         for(int it=0;it<4;it++)h-=(2*sqrt(g*h)-river/h-R)*h/(sqrt(g*h)+river/h);
         flux[n]=V{h,-river}.flux();
         for(int j=0;j<n+1;j++)q[j]+=.5*flux[j].h/sub;
         for(int j=0;j<n;j++){
            V v=u[j]+(flux[j]-flux[j+1])*(dt/dx);
            v.q-=dt*g/(C*C)*u[j].q*abs(u[j].q)/(u[j].h*u[j].h);
            u[j]=rk==0?v:(v+old[j])*.5;
            if(!(u[j].h>1. && (u[j].c()+abs(u[j].q/u[j].h))*dt/dx<.8))return -1;
         }
      }
    }
 }
 for(int j=0;j<n;j++){state[2*j]=u[j].h;state[2*j+1]=u[j].q;}
 return 0;
}

