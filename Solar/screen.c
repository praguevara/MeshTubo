/* MT1-E. Host-only energy screen. Independent timers and temperature approximations.
   Input is hourly UTC. All charge and measurement calculations in mA and V. */
#include <math.h>
#define MESHTUBO_HOST_TEST 1
#include "../Firmware/t20_b3/charge.h"
#include "thermal.h"
#define N (T20_SLOTS+1)
static inline double min2(double a,double b){return a<b?a:b;}
static inline double max2(double a,double b){return a>b?a:b;}
static double clip(double x,double l,double h){return x<l?l:x>h?h:x;}
/* A deliberately approximate 4.2 V Li-ion OCV curve, not an EVE measurement. */
static double ocv(double x){
    static const double soc[]={0,.01,.03,.06,.10,.20,.30,.40,.50,.60,.70,.80,.90,1};
    static const double v[]={2.80,3.15,3.28,3.36,3.46,3.55,3.62,3.67,3.72,3.78,3.85,3.95,4.07,4.20};
    int j=1;while(j<13 && soc[j]<x)j++;
    return v[j-1]+(v[j]-v[j-1])*(x-soc[j-1])/(soc[j]-soc[j-1]);
}
void screen(int hrs,const double*g,const double*amb,const double*heat,const double*x,double*z) {
    const double panel=x[0],nominal=x[1],cap=x[2],perf=x[3],top=x[4],adc=x[5],warm=x[6],vin=x[7],k=x[8];
    const int dyn=x[9],timer=x[10],fixed=x[11],step=x[12];
    const double lo=x[13],hi=x[14];
    int tick[N],mv[N],a=0,b=0,start=0; double soc=.6,v=ocv(soc),vt=v,mn=5,mx=0,peak=-100;
    struct zone pcb={amb[0],amb[0]},cell=pcb;
    double pp=0,pc=0; int hot=0,cold=0,dwell=0,hold=0,high=0,charged=0,maxv=0;
    double limit=x[17],ilim=x[18],cool_cap=x[19],fast=0;
    int freeze=0, priorcool=0,offrun=0,longest=0;
    double winterOff=0,winterGain=0,winterCapped=0,winterCold=0,winterExcess=0,winterOpen=0,winterM=0,winterDemand=0;
    double totalGain=0,airCold=0,overheat=0; int shed=0; long off=0;
    double airmax=-100,wallmax=-100,tcmax=-100,hotair=0,hotwall=0; int faults=0,first=-1,uv=-1,over=0,cumtime=0,at=0,cause=0,thermal=0;
    for(int h=0;h<hrs;h++){
        const double pv=g[h]<12?0.:min2(panel*g[h]*perf/6.,ilim);
        
        double tc=amb[h]+(dyn?0:warm*heat[h]*.001);
        for(int mm=0;mm<60;mm+=step){
            int now=h*60+mm;
            if(x[16]>0) shed = shed ? (vt+adc*.001)<3.65 : (vt+adc*.001)<=3.50;
            if(shed && h>=92*24)off+=step;
            double load=shed?x[16]:nominal;
            double room=pv-load;
            if(dyn){
                step_zone(&pcb,.009852,12.,k,heat[3*h+2],amb[h],heat[3*h],pp);
                step_zone(&cell,.006535,45.,.056,heat[3*h+2],amb[h],heat[3*h+1],pc);
                tc=cell.part;
            }
            double r=.57+.06*.025*max2(0,20.-tc); /* 60 cell and clips, 240 fuse, 50 pair, 120 shunt plus 100 board */
            int read=(int)(vt*1000+adc+.5);
            if((read<3000 || (read<=3300 && pv>0)) || read>4250 || v+min2(room,0)*r*.001<3.0){
                uv=now; if(first<0){first=now;cause=2;}break;
            }
            if(a!=b&&tick[a]<=now-T20_SLOTS)a=(a+1)%N;
            while(a!=b&&mv[(b+N-1)%N]>=read)b=(b+N-1)%N;
            tick[b]=now;mv[b]=read;b=(b+1)%N;
            int target=fixed?(int)top:t20_target(mv[a],now-start>=T20_SLOTS);
            if(target>top)target=top;
            hot=tc>=(hot?hi-4.3:hi);cold=tc<=(cold?lo+4.2:lo);
            freeze=tc<=(freeze?lo:lo-4.21);
            int cool=cold && cool_cap>0 && !freeze;
            if(cool!=priorcool)dwell=0;
            priorcool=cool;
            double current=cool ? cool_cap:limit;
            if(cool && target>4000)target=4000;
            if(read>=target)hold=1;
            else if(read<=target-100)hold=0;
            /* Input present is approximated by POA >=12. While enabled, supplement pauses the timer. */
            int eligible=pv>0&&!hot&&(!cold||cool)&&!hold;
            int permit=eligible&&dwell>=1&&!hold;
            dwell=eligible?dwell+step:0;
            if(!permit)fast=0;
            double ch=0;
            if(permit && room>0){
                double cv=max2(0,(target*.001-v)*1000/r);
                if(cv<=limit*.1&&room>=cv){hold=1;fast=0;}
                else{
                    ch=min2(current,min2(room,cv));fast+=step*((x[15] && !cool && room<current && room<cv)?.5:1.);
                    if(timer&&fast>=timer){
                        if(first<0){first=now+step;cause=1;}
                        faults++;fast=0;hold=0;dwell=0;start=now+step;a=b=0;
                        /* Only for sensitivity, assume supervised restart after this event. */
                    }
                }
            }
            double drain=max2(-room,0.),net=ch-drain;
            if(dyn){
                pp=.001*(ch*(vin-.4-v)+vin*min2(load,pv)+v*drain);
                pc=net*net*1.e-6*.06;
            }
            soc=clip(soc+(.99*ch-drain-.052)*step/(60.*cap),0,1);
            v=ocv(soc);vt=v+net*r*.001;
            if(ch>0)vt=min2(vt,target*.001);
            if(h>=92*24){
                offrun=shed ? offrun+step:0;
                if(offrun>longest)longest=offrun;
                totalGain+=ch*step;
                airCold+=step*(ch>0 && (cell.wall+tc)*.5<0);
                overheat+=step*(pcb.part>80);
                if(heat[3*hrs+h]){
                    winterM+=step;
                    winterOff+=step*shed;
                    winterGain+=step*ch;
                    winterOpen+=step*max2(0,room);
                    winterDemand+=step*drain;
                    if(cold&&!cool)winterCold+=step*max2(0,room);
                    if(ch>=current-.00001 && room>current){
                        winterCapped+=step;
                        winterExcess+=step*(room-current);
                    }
                }
                if(ch>0){
                    double air=.5*(cell.wall+tc);
                    airmax=max2(airmax,air); wallmax=max2(wallmax,cell.wall);tcmax=max2(tcmax,tc);
                    hotair+=step*(air>45);hotwall+=step*(cell.wall>45);
                }
                mn=min2(mn,vt);mx=max2(mx,vt);peak=max2(peak,tc);
                high+=step*(target==4200);charged+=step*(target==4200&&ch>0);
                maxv+=step*(vt>=4.1);thermal+=step*((hot||(cold&&!cool))&&room>0);
                over+=step*(tc>=60);cumtime+=step;
                at+=step*(target>4000);
            }
        }
        if(uv>=0)break;
    }
    const double stats[]={first<0?-1:first/1440.,cause,faults,uv<0?-1:uv/1440.,cumtime/1440.,cumtime?mn:NAN,cumtime?mx:NAN,high/60.,charged/60.,maxv/60.,cumtime?peak:NAN,over/60.,thermal/60.,at/60.};
    for(int i=0;i<14;i++){ z[i]=stats[i]; } z[14]=airmax; z[15]=wallmax; z[16]=tcmax; z[17]=hotair/60.; z[18]=hotwall/60.; z[19]=off/60.;
    z[20]=longest/60.;z[21]=winterOff/60.;z[22]=winterGain/60.;z[23]=winterCapped/60.;
    z[24]=winterCold/60.;z[25]=winterExcess/60.;z[26]=winterOpen/60.;z[27]=winterM/60.;z[28]=winterDemand/60.;
    z[29]=totalGain/60.;z[30]=airCold/60.;z[31]=overheat/60.;
}
