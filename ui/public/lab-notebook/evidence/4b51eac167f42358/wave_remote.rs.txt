//! Add a disconnected water cell beyond a column of rock, never a flux boundary.
#![allow(dead_code)]
mod shallow2d;
use shallow2d::{Grid,Scheme};
use std::f64::consts::PI;
use std::io::{self,BufRead};
pub const G:f64=9.81;
const H:f64=0.0968;

fn main() {
    for line in io::stdin().lock().lines(){
        let row=line.unwrap();
        let a:Vec<f64>=row.split_whitespace().map(|s|s.parse().unwrap()).collect();
        assert_eq!(a.len(),6);
        let (k,l,dt,amp,s,n)=(a[0],a[1],a[2]/1000.,a[3],a[4],a[5] as usize);
        let m=if s<0. {n} else {n+2};
        let freq=(G*H).sqrt()+s.max(0.);
        let deep=freq.powi(2)/G;
        let bed=(0..m*n).map(|i| {
            if i%m<n { Some(-H) }
            else if i==n+1 && s>=0. {Some(-deep)}
            else {None}
        }).collect();
        let g=Grid{nx:m,ny:n,dx:0.1,bed,manning:vec![0.;m*n],
            kind:vec![None;m*n],cover:vec![0.;m*n],vegetation:vec![],scheme:Scheme::Explicit};
        let mut w=g.at_rest(0.);
        let basis:Vec<f64>=(0..m*n).map(|i|{
            let c=|u:f64,b:usize| (u*PI*(b as f64+0.5)/n as f64).cos();
            if i%m<n {c(k,i%m)*c(l,i/m)} else {0.}
        }).collect();
        let norm=basis.iter().map(|v|v*v).sum::<f64>();
        for (v,b) in w.eta.iter_mut().zip(&basis){*v=amp*b;}
        let initial=g.volume(&w);
        let mut steps=0;
        for cycle in 0..=60 {
            if cycle>0{steps+=g.advance(&mut w,dt,&[],&[],(0.,0.)).substeps;}
            let eta=w.eta.iter().enumerate().filter(|(i,_)|i%m<n).map(|(_,x)|x*x).sum::<f64>();
            let extra=if s>=0.{w.eta[n+1].abs()}else{0.};
            let momentum=w.u.iter().chain(&w.v).map(|x|x*x).sum::<f64>()*H/G;
            let lowest=w.eta.iter().enumerate().filter(|(i,_)|i%m<n).map(|(_,v)|v+H).fold(f64::INFINITY,f64::min);
            let gain=(eta+momentum)/(amp*amp*norm);
            let projection=w.eta.iter().zip(&basis).map(|(v,b)|v*b).sum::<f64>()/(norm*amp);
            let error=(g.volume(&w)-initial).abs()/(H*0.01*(n*n) as f64);
            println!("{} {} {} {} {} {} {}",cycle,gain,projection,error,lowest,steps,extra);
        }
    }
}
