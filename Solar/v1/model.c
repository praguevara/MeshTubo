/* MeshTubo v1.0 energy model. Hourly weather, one-minute steps, mA and V. */
#include <math.h>
#include "thermal.h"
static double ocv(double x){ /* same approximate Li-ion curve as screen.c */
  static const double s[]={0,.01,.03,.06,.10,.20,.30,.40,.50,.60,.70,.80,.90,1},v[]={2.80,3.15,3.28,3.36,3.46,3.55,3.62,3.67,3.72,3.78,3.85,3.95,4.07,4.20};
  int j=1;while(j<13&&s[j]<x)j++;return v[j-1]+(v[j]-v[j-1])*(x-s[j-1])/(s[j]-s[j-1]);}
/* p: 0 watts 1 yield 2 rx mA 3 tx mA avg 4 cap mAh 5 ICHG 6 VREG 7 cold_in 8 cold_out 9 hot_in 10 hot_out 11 soc0 12 timer min 13 k pcb
   out per hour: soc, on minutes (receiving), tx minutes allowed, cold-blocked mAh, charge mAh, cell C */
void run(int n,const double*g,const double*ta,const double*ht,const double*p,double*out){
  double soc=p[11],v=ocv(soc),vt=v; struct zone pcb={ta[0],ta[0]},cell=pcb; double pp=0,pc=0;
  int cold=0,hot=0,done=0,off=0,tf=0; double fast=0,pre=0;
  for(int h=0;h<n;h++){
    double on=0,txm=0,cb=0,cm=0,pv=g[h]<12?0:p[0]*g[h]*p[1]/6.; 
    if(pv==0){fast=pre=0;tf=0;done=0;}              /* panel gone: charger resets */
    for(int m=0;m<60;m++){
      step_zone(&pcb,.009852,12.,p[13],ht[3*h+2],ta[h],ht[3*h],pp);
      step_zone(&cell,.007,70.,.056,ht[3*h+2],ta[h],ht[3*h+1],pc);
      double tc=cell.part,r=.38+.0034*fmax(0,25.-tc);   /* cell, 2 A fuse, FETs, wires, copper; colder is worse */
      if(tc<=p[7])cold=1;else if(tc>=p[8])cold=0;
      if(tc>=p[9])hot=1;else if(tc<=p[10])hot=0;
      if(!off&&v<3.03)off=1; else if(off&&v>=3.18)off=0;   /* charger's own battery cutoff and reconnect */
      int tx=!off&&v>3.2; double load=p[2]+(tx?p[3]:0);
      double drain=0,ch=0; int alive;
      if(off){alive=pv>=load+2;}                       /* needs panel alone */
      else {alive=1;drain=fmax(0,load-pv);}
      double room=pv-(alive?load:0);
      if(pv>0&&room>0){
        double cv=fmax(0,(p[6]-v)*1000/r),lim=v<3.0?.2*p[5]:p[5];
        if(done&&v<p[6]-.1){done=0;fast=0;}
        double want=fmin(lim,fmin(room,cv));
        if(cold||hot)cb+=(cv>0&&!done)?want/60.:0;
        else if(!done&&!tf){
          if(cv<=.1*p[5]&&room>=cv)done=1;
          else{ch=want; if(v<3.0){pre++;if(pre>=p[12]/4)tf=1;}else{fast++;if(fast>=p[12])tf=1;}}
        }
      }
      pp=.001*(ch*(5.6-v)+5.6*fmin(load,pv)+v*drain); pc=pow(ch-drain,2)*1e-6*.06;
      soc+=(.99*ch-drain-.03)/(60.*p[4]); if(soc<0)soc=0; if(soc>1)soc=1;
      v=ocv(soc); on+=alive; txm+=alive&&(tx||(off&&pv>140)); cm+=ch/60.;
    }
    double*o=out+6*h;o[0]=soc;o[1]=on;o[2]=txm;o[3]=cb;o[4]=cm;o[5]=cell.part;
  }
}
