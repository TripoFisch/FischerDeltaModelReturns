// Research kernel only. Density on cells, circulation and streamfunction on
// interior corners. The sealed outer ring of the streamfunction is zero.
// Positive z is upward. u = psi_z and w = -psi_x. Vorticity w_x - u_z
// therefore equals -laplacian(psi) and gains -g' * dc/dx.
#include <algorithm>
#include <cmath>

namespace {
inline double slope(double m, double p, double theta) {
    if (m * p <= 0) return 0;
    const double mag = std::min(.5 * std::abs(m+p),
                                theta * std::min(std::abs(m), std::abs(p)));
    return std::copysign(mag, m);
}

// One conservative face. Reflect the end cell at a no-flux wall.
inline double flux(double u, const double *q, int step, bool lo, bool hi,
                   double theta, double kh) {
    const double jump = q[step] - q[0];
    const double c = (u>0)
        ? q[0] + (lo ? 0 : .5*slope(q[0]-q[-step], jump, theta))
        : q[step] - (hi ? 0 : .5*slope(jump, q[2*step]-q[step], theta));
    return u*c - kh*jump;
}
}

// Update the wall vorticity for a no-slip bottom and end walls, or
// free slip at every boundary. Use a free-slip rigid lid in both cases.
extern "C" double current(int nx, int nz, double dx, double dz, int solid,
        const double* psi, double* omega, double* u, double* w) {
    const int p=nx+1;
    double umax=0, wmax=0;
    for(int j=0; j<=nz; ++j) {
        for(int i=0; i<=nx; ++i) {
            const int a=j*p+i;
            if(j<nz) {
                u[a]=(psi[a+p]-psi[a])/dz;
                umax=std::max(umax, std::abs(u[a]));
            }
            if(i<nx) {
                w[a]=(psi[a]-psi[a+1])/dx;
                wmax=std::max(wmax, std::abs(w[a]));
            }
            if(j==0 || j==nz || i==0 || i==nx) {
                omega[a]=0;
                if(solid && j==0) omega[a]=-2*psi[a+p]/(dz*dz);
                if(solid && i==0) omega[a]=-2*psi[a+1]/(dx*dx);
                if(solid && i==nx) omega[a]=-2*psi[a-1]/(dx*dx);
            }
        }
    }
    return umax/dx+wmax/dz;
}

extern "C" void rhs(int nx, int nz, double dx, double dz, double gp,
        double nu, double K, double theta, const double* c,
        const double* om, const double* u, const double* w,
        double* dc, double* dom) {
    const int p=nx+1;
    std::fill(dc,dc+nx*nz,0.);
    std::fill(dom,dom+p*(nz+1),0.);
    for(int j=0; j<nz; ++j) for(int i=0; i<nx; ++i) {
        const int k=j*nx+i, v=j*p+i;
        if(i+1<nx) {
            double f=flux(u[v+1],c+k,1,i==0,i+2==nx,theta,K/dx)/dx;
            dc[k]-=f;
            dc[k+1]+=f;
        }
        if(j+1<nz) {
            double f=flux(w[v+p],c+k,nx,j==0,j+2==nz,theta,K/dz)/dz;
            dc[k]-=f;
            dc[k+nx]+=f;
        }
        // Dual mesh. Average the four neighboring face velocities.
        if(j>0) {
            double a=.25*(u[v]+u[v+1]+u[v-p]+u[v+1-p]);
            double f=flux(a,om+v,1,i==0,i+1==nx,theta,nu/dx)/dx;
            if(i>0) dom[v]-=f;
            if(i+1<nx) dom[v+1]+=f;
        }
        if(i>0) {
            double b=.25*(w[v]+w[v-1]+w[v+p]+w[v+p-1]);
            double f=flux(b,om+v,p,j==0,j+1==nz,theta,nu/dz)/dz;
            if(j>0) dom[v]-=f;
            if(j+1<nz) dom[v+p]+=f;
        }
        if(i>0 && j>0)
            dom[v]-=.5*gp*((c[k]-c[k-1])+(c[k-nx]-c[k-nx-1]))/dx;
    }
}

