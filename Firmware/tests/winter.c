/* SPDX-License-Identifier: MIT
 * Host-only thermal interlock decision model. Never link to the device.
 * The installed PCB has no independent reference inputs. All temperatures
 * below are simulated calibrated observations, in tenths of a degree C.
 */
#if !defined(MT1_HOST_TEST) || defined(__ZEPHYR__) || defined(__arm__)
#error "Offline only"
#endif
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include "charge.h"
enum band {NORMAL, STOP, COOL, WARM};
struct sample {
 int t, air, surface, wall, vbat, age_ms, band;
 bool pg, attached, reference_ok, load_proven, timer_fault, irq, drift;
};
struct guard {int last, since, band; bool armed, fault, hold;};
static int request(struct guard *g,struct sample x,int adaptive){
 const int ceiling=adaptive>4000 ? 4000 : adaptive;
 if (x.timer_fault || x.drift || x.t<=g->last || !x.attached || x.band==WARM ||
     x.band<0 || x.band>3 || (adaptive!=3900 && adaptive!=4000 && adaptive!=4200)
     || x.vbat<3000 || x.vbat>4250) g->fault=true;
 if (x.vbat>=ceiling) g->hold=true;
 if (x.vbat<=ceiling-100) g->hold=false;
 bool gap=x.t-g->last>=10000;
 g->last=x.t;
 bool range=x.air>=20 && x.air<=430 && x.surface>=20 && x.surface<=430 &&
   x.wall>=20 && x.wall<=430;
 if(g->fault || !range || !x.pg || x.irq || gap || !x.reference_ok || x.age_ms<0 ||
    x.age_ms>=5000 || !x.load_proven || x.vbat<=3300 || g->hold || x.band==STOP){
  g->armed=false;return 0;
 }
 if(!g->armed || g->band!=x.band){g->since=x.t; g->band=x.band;g->armed=true;}
 if(x.t-g->since<60000) return 0;
 return x.band==COOL?50:100;
}
int main(void){
 int count=0;
 int temperatures[]={-10,0,19,20,90,280,430,431,450,600};
 for(int b=0;b<4;b++) for(int a=0;a<10;a++)for(int s=0;s<10;s++)for(int w=0;w<10;w++){
   struct guard g={0};
   struct sample x={0,temperatures[a],temperatures[s],temperatures[w],3750,0,b,true,true,true,true,false,false,false};
   for(int i=1;i<=13;i++){
    x.t=i*5000;int q=request(&g,x,4200);
    int expected=(i==13 && a>=3 && a<=6 && s>=3 && s<=6 && w>=3 && w<=6) ? (b==0?100:b==2?50:0):0;
    assert(q==expected);count++;
   }
 }
 for(int mode=0;mode<10;mode++){
   struct guard g={0};struct sample x={0,120,105,135,3800,0,0,true,true,true,true,false,false,false};
   for(int i=1;i<=13;i++){x.t=i*5000;assert(request(&g,x,4200)==(i==13?100:0));}
   struct sample bad=x;bad.t+=5000;
   switch(mode){
    case 0:bad.pg=false;break;case 1:bad.age_ms=5000;break;case 2:bad.attached=false;break;
    case 3:bad.timer_fault=true;break;case 4:bad.drift=true;break;case 5:bad.band=COOL;break;
    case 6:bad.irq=true;break;case 7:bad.reference_ok=false;break;case 8:bad.load_proven=false;break;
    case 9:bad.vbat=4000;break;
   }
   assert(request(&g,bad,4200)==0);
   x.t=bad.t;x.band=COOL;
   for(int j=1;j<=13;j++){
     x.t+=5000;int val=request(&g,x,4200);
     assert(val==(((j==13 || (mode==5 && j==12)) && !(mode>=2&&mode<=4))?50:0));
   }
 }
 printf("PASS %d thermal/time checks and ten transition sequences. 4.00 V winter ceiling. Air, wall, reference, contact and load inputs are hypothetical.\n",count);
}
