//! Isolated closed basin. No open boundaries or background velocity.
#![allow(dead_code)]
mod shallow2d;
use shallow2d::{Grid,Scheme};
use std::f64::consts::PI;
use std::io::{self,BufRead};
pub const G: f64 = 9.81;
const H:f64=0.0968;
const N:usize=24;

fn main(){
    let g=Grid{nx:N,ny:N,dx:0.1,bed:vec![Some(-H);N*N],manning:vec![0.;N*N],
        kind:vec![None;N*N],cover:vec![0.;N*N],vegetation:vec![],scheme:Scheme::Explicit};
    for line in io::stdin().lock().lines(){
        let row=line.unwrap();
        let args:Vec<f64>=row.split_whitespace().map(|s|s.parse().unwrap()).collect();
        assert_eq!(args.len(),4);
        let (k,l,dt,amp)=(args[0],args[1],args[2]/1000.,args[3]);
        let mut w=g.at_rest(0.);
        let basis:Vec<f64>=(0..N*N).map(|i|{
            let c=|u:f64,m:usize| (u*PI*(m as f64+0.5)/N as f64).cos();
            c(k,i%N)*c(l,i/N)
        }).collect();
        let norm=basis.iter().map(|v|v*v).sum::<f64>();
        for (v,b) in w.eta.iter_mut().zip(&basis){*v=amp*b;}
        let initial=g.volume(&w);
        let mut n=0;
        for cycle in 0..=60 {
            if cycle>0{n+=g.advance(&mut w,dt,&[],&[],(0.,0.)).substeps;}
            let eta=w.eta.iter().map(|x|x*x).sum::<f64>();
            let momentum=w.u.iter().chain(&w.v).map(|x|x*x).sum::<f64>()*H/G;
            let lowest=w.eta.iter().map(|v|v+H).fold(f64::INFINITY,f64::min);
            let gain=(eta+momentum)/(amp*amp*norm);
            let projection=w.eta.iter().zip(&basis).map(|(v,b)|v*b).sum::<f64>()/(norm*amp);
            let error=(g.volume(&w)-initial).abs()/initial;
            println!("{} {} {} {} {} {}",cycle,gain,projection,error,lowest,n);
        }
    }
}
