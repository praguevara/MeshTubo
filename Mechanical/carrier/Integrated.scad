// MeshTubo 33VA indexed cradle. Millimetres from service rim, top of PCB z=-7.
// No cell permitted at this stage. Use solid insulating gauges only.
use <Antenna.scad>
part="layout"; // [layout,fixture,rail,top,upper,rail_print,top_print,upper_print,cell,guard,leaf_left,leaf_right,board,power,mcu,radio,bead,wrap,key,key_print,w0,w1,w2,w3,plug,jacket,tap,wire,pipe,bare,trial,band1,band2]
$fn=80;
face=-7;
C=2.825;
R=9.225;
x0=20; x1=214;
neg=26.5; pos=96.5;
M=(pos+neg)/2;
len=64.95;
tip=M+len/2;
tube=488;
module bar(a,b,width,low,high,y=0){translate([a,y-width/2,low])cube([b-a,width,high-low]);}
module ax(a,b,r,z=C){translate([a,0,z])rotate([0,90,0])cylinder(h=b-a,r=r);}
module yz(a,b,pts){
 multmatrix([[0,0,1,a],[1,0,0,0],[0,1,0,0],[0,0,0,1]])linear_extrude(b-a)polygon(pts);
}
// Lower spine with angled wings. Only bearing strips touch board back face.
module rail(){
 difference(){
  union(){
   bar(19,224.85,9,-11.95,-9.6);
   translate([-6,0,0])intersection(){bar(227,239,9,-11.95,-9.60);rf_key(0);}
   for(x=[32.5,50,73,90.5,112,137,157,184,209]){
    a=x-3;b=x+3;
    yz(a,b,[[-4.45,-11.91],[4.45,-11.91],[6.68,-9.68],[6.68,-8.60],[-6.68,-8.60],[-6.68,-9.68]]);
    for(i=[-1,1])scale([1,i,1])
     yz(a,b,[[3,-11.4],[5.35,-11],[8.65,-9.5],[9.2,-8.60],[3,-8.60]]);
   }
   for(x=[19.3,214.7])bar(x-.42,x+.42,7.2,-10,-7.00);
  }
  bar(19.77,214.23,20.56,-8.6,20);
  for(x=[neg,pos]) translate([x,0,-13])cylinder(h=8,d=5.1);
  translate([22.2,0,-13])bar(-1.6,1.6,7.5,0,9);
  for(y=[5,8])translate([102.5,y,-13])cylinder(h=8,d=3.0);
 }
}
// Top cradle drops over soldered contacts. Insulating backing towers sit outside
// each end. No metal over the cylindrical can. The centre hole labels polarity.
module tower(x,s){
 translate([x,0,0])scale([s,1,1])difference(){
  union(){
   bar(-2.2,-.45,12,-7,7.3);
   for(i=[-1,1])scale([1,i,1]){
    bar(-2.2,1.90,2.4,-7,7.70,4.87);
    bar(-1.35,6.35,4.5,-7,-4.65,7.0);
    bar(-1.35,1.90,2.1,-7,1.4,6.6);
   }
   // Centre left open so the cradle can lower over a relaxed leaf.
  }
  bar(-1.4,5,4,-7.2,-5.9);
  if(s<0)for(z=[0,90])translate([-2.3,0,2.825])rotate([z,0,0])bar(0,2.4,6,-.65,.65);
  if(s>0)translate([-2.3,0,2.825])bar(0,2.4,6,-.65,.65);
 }
}
module top(){
 difference(){
  union(){
   for(i=[-1,1])scale([1,i,1]){
    bar(28.2,94.8,2.6,-7,-4.60,7.65);
    for(x=[33.35,51.25,71,90.4])bar(x-1.6,x+1.6,7.15,-7,2.25,6.1);
    // Offset key at x=38.5. Guides leave a 7.5 mm gap for the 6 mm part.
    for(x=[33.75,43.25])
        bar(x-1,x+1,4.0,-7,3.8,8.5);
    // At x=84.5 the two shoulders reject reversed keys.
    bar(80.65,88.35,4.65,-7,6.95,8.87);
    yz(80.65,88.35,[[7,-7],[10.9,-7],[11.3,-4.7],[11.3,6.95],[7,6.95]]);
   }
   tower(neg,1);tower(pos,-1);
  }
  ax(28.75,94.25,9.50);
  bar(28.75,94.25,19,2.825,10);
  // Trim underside of terminal arms for glue / leaded joint fillets.
  for(x=[neg,pos])translate([x,0,face-.1])cylinder(d=3.8,h=1.2);
 }
}
// Index an already identified sleeve near its negative end with a dielectric
// U-collar. Conformal adhesive shim inside arc. Open underside. It does not detect polarity.
module key(){
 translate([38.5,0,C]){
   difference(){
     union(){
       intersection(){ax(-3,3,10.36,0);bar(-4,4,22,0,12);}
       for(k=[-1,1])scale([1,k,1])bar(-3,3,2.60,-6.45,1.55,9.95);
     }
     ax(-4,4,9.43,0);
     bar(-4,4,18.86,-7,0);
   }
 }
}
// Insulating positive shoulder washer 0.18 mm. Not a reverse-polarity key.
module guard(){difference(){ax(tip,tip+.18,8.85);ax(tip-.1,tip+.3,4.32);}}
// End leaf fixed section and compressed tip idealisation. The 3.95 mm catalogue
// free reach and actual contact force need checking on inert gauges.
module leaf(x,s,L=len){
 q=(pos-neg-L)/2-.15;
 translate([x,0,face])scale([s,1,1]){
  bar(-.15,.15,6.35,0,13.07);
  bar(-.15,.15,.97,-4.32,.1);
  for(i=[0:15])hull(){for(k=[i,i+1])let(t=k*180/16)
   translate([.74-.74*cos(t),0,13.03+.66*sin(t)])rotate([90,0,0])cylinder(r=.15,h=6.35,center=true,$fn=20);}
  for(v=[[[1.48,13.03],[q,9.34]],[[q,9.34],[q-.68,6.18]]])
   hull(){for(p=v)translate([p[0],0,p[1]])rotate([90,0,0])cylinder(r=.15,h=6.35,center=true,$fn=20);}
 }
}
module board(){difference(){
 translate([0,0,-8.6])linear_extrude(1.6)polygon([[20,-9],[21,-10],[213,-10],[214,-9],[214,9],[213,10],[21,10],[20,9]]);
 for(x=[neg,pos])translate([x,0,-10])cylinder(d=1.20,h=5);
 for(y=[5,8])translate([102.5,y,-10])cylinder(d=.80,h=5);
 for(y=[-2,2])translate([22.2,y,-10])cylinder(d=1.05,h=5);
}}
module power(){
 // F1 and R20 land-bounding boxes, 2.4mm high. Separate from downstream zones.
 bar(100.385,102.415,4.56,face,face+2.4,1.52);
 bar(100.7,102.1,3.0,face,face+2.4,-3.2);
 bar(105,164.5,18,face,face+2.4);
 bar(176.5,186.4,18,face,face+2.4);
}
module mcu(){bar(164.5,176.5,17.2,face,face+2.37,-.35);}
module radio(){
 bar(186.4,212.6,16.2,face,face+1.02);
 bar(187.48,206.8,12.85,face+1.02,face+3.20);
 bar(206.7,211.48,5.36,face+1.02,face+3.20);
 for(y=[-4.84,4.84])translate([209.72,y,face+1.02])cylinder(h=1.14,d=2.93);
}
module plug(mated=2.20){
 lift=mated-2.2;
 translate([209.72,-4.84,-4.84])cylinder(d=3.0,h=1.06+lift);
 translate([209.72,-4.84,-4.4+lift])rotate([0,0,-24])translate([0,-.96,-.6])cube([3.65,1.92,1.18]);
}
function coax(lift=0)=let(a=24,r=7.15,xc=234-r,
 straight=(xc-209.72-r*sin(a))/cos(a),yc=-4.84-straight*sin(a)+r*cos(a))
 concat([for(j=[0:18])let(t=j/18)[209.72+straight*t*cos(a),-4.84-straight*t*sin(a),-4.4+lift+(5.48-lift)*(1-cos(180*t))/2]],
 [for(k=[1:23])let(q=-90-a+(90+a)*k/23)[xc+r*cos(q),yc+r*sin(q),1.08]]);
module tap(){
 rf_segment([234,-4.88,1.08],[234,2.1,1.08],.56);
 rf_segment([234,-4.87,.74],[234,-3,.68],.88);
 rf_segment([234,2,1.08],[234,3,.75],.32);
 for(i=[-1,1])translate([234,3*i,.72])sphere(d=1.35,$fn=24);
}
function dir(p)=p/norm(p);
function rp(p,i,t,r)=let(
 d=i==0?dir(p[1]-p[0]):i==len(p)-1?dir(p[i]-p[i-1]):dir(p[i+1]-p[i-1]),
 u=dir(cross([0,1,0],d)), v=cross(d,u))
 p[i]+r*(u*cos(t)+v*sin(t));
module line(p,d){
 m=20;k=len(p)-1;
 polyhedron(points=[for(i=[0:k],j=[0:m-1])rp(p,i,360*j/m,d/2)],
 faces=concat([for(j=[1:m-2])[0,j,j+1]],[for(j=[1:m-2])[m*k,m*k+j+1,m*k+j]],
 [for(i=[0:k-1],j=[0:m-1])each let(a=i*m+j,b=i*m+(j+1)%m)[[a,a+m,b+m],[a,b+m,b]]]),convexity=12);
}
// One bonded bead. Leads leave along +X to TH1 on the +Y edge.
theta=40;
function loc(u,v)= [u*cos(theta)-v*sin(theta),C+u*sin(theta)+v*cos(theta)];
function beadpt(q,e=.55) = loc(R+1,q*e);
module bead(){translate([0,loc(R+1,0)[0],loc(R+1,0)[1]-C])ax(56.525,61.525,1);}
module wrap(){
 difference(){
  hull(){
   ax(56.525,61.525,R+.08);
   translate([0,loc(R+1,0)[0],loc(R+1,0)[1]-C])ax(56.525,61.525,1.08);
  }
  hull(){
   ax(56.5,61.55,R);
   translate([0,loc(R+1,0)[0],loc(R+1,0)[1]-C])ax(56.5,61.55,1);
  }
 }
}
// 0.81 mm lead jacket. Local staggered splices in separate layer.
function path(n)=let(s=n%2==0?-1:1, d=n==2?1:-1, yy=d==1?5:8,
 initz=beadpt(d,.8)[1], inity=beadpt(d,.8)[0],bend=7.5, start=102.5-bend,
 xpre=91.9, denom=start-xpre+bend*PI/2)
 n<2?concat([for(j=[0:10])let(t=j/10)[12+4.2*t,s*(1.27+.73*(1-cos(180*t))/2),0]],
 [for(j=[1:24])let(t=j/24)[16.2+6*sin(90*t),2*s,-6+6*cos(90*t)]],[[22.2,s*2,-6.5]]):
 concat([for(j=[0:10])let(t=j/10,v=beadpt(d,.55+.125*(1-cos(180*t))))[61.525+3.475*t,v[0],v[1]]],[[xpre,inity,initz]],
 [for(j=[1:12])let(t=j/12)[xpre+(start-xpre)*t,inity+(yy-inity)*(1-cos(180*t*(start-xpre)/denom))/2,initz]],
 [for(j=[1:36])let(t=j/36)[start+bend*sin(90*t),inity+(yy-inity)*(1-cos(180*(start-xpre+t*PI*bend/2)/denom))/2,initz-bend*(1-cos(90*t))]],[[102.5,yy,-6.46]]);
module filament(n){line(path(n),n<2?1.30:.81);}
module sleeve(d){
 x=d==1?69.25:84.5;
 p=beadpt(d,.8);
 translate([0,p[0],p[1]-C])difference(){
  ax(x-4,x+4,.75);
  ax(x-4.1,x+4.1,.41);
 }
}
module cell(){ax(M-len/2,M+len/2,R);}
module wire(){translate([-6,0,0])jpole();}
module aerial(){translate([-6,0,0])upper();}
// Retaining tape envelope, 0.2 mm radial build at two stations.
// Heat resistant, nonconductive restraint is required. Tape not printable.
// Tangent envelopes include two lead jackets at x=76.0.
module strap_hull(x,half,extra){
 hull(){
  ax(x-half,x+half,R+extra);
  if(x>65)for(d=[-1,1])translate([0,beadpt(d,.8)[0],beadpt(d,.8)[1]-C])ax(x-half,x+half,.405+extra);
  bar(x-half,x+half,9+2*extra,-11.95-extra,-11.4);
  bar(x-half,x+half,17.4+2*extra,-9.54-extra,-9.40);
  bar(x-half,x+half,20+2*extra,-8.60-extra,-6.8);
 }
}
module band(x){difference(){strap_hull(x,2.5,.18);strap_hull(x,3,.006);}}
module layout(all=true){
 color("#2a4466"){rail();top();aerial();}
 color("#148358")board();
 color("#636871"){mcu();radio();power();}
 color("#ebca63"){plug();leaf(neg,1);leaf(pos,-1);}
 color("#f2daa2")line(coax(),1.13);
 color("#cc6726")wire();
 color("silver")tap();
 if(all){color("#00a68b")cell();color("white")guard();color("#125e63"){band(47);band(76);}}
 for(i=[0:3])color(["orange","black","yellow","blue","tomato","pink"][i])filament(i);
 color("#ec6021")bead();color("DimGrey"){sleeve(1);sleeve(-1);} color("White")wrap(); color("#ECB143")key();
}
if(part=="layout")layout();
if(part=="fixture")layout(false);
if(part=="rail")rail();
if(part=="top")top();
if(part=="upper")aerial();
if(part=="rail_print")translate([-18.88,0,11.95])rail();
if(part=="top_print")translate([-24.3,0,7])top();
if(part=="upper_print")translate([-231.23,0,11.95])upper();
if(part=="splice1")sleeve(1);
if(part=="splice2")sleeve(-1);
if(part=="cell")cell();
if(part=="guard")guard();
if(part=="leaf_left")leaf(neg,1);
if(part=="leaf_right")leaf(pos,-1);
if(part=="board")board();
if(part=="power")power();
if(part=="mcu")mcu();
if(part=="radio")radio();
if(part=="bead")bead();
if(part=="wrap")wrap();
if(part=="key")key();
if(part=="key_print")rotate([0,-90,0])translate([-35.5,0,-C])key();
for(i=[0:3])if(part==str("w",i))filament(i);
if(part=="plug")plug();
if(part=="plug2")plug(2.5);
if(part=="jacket")line(coax(),1.13);
if(part=="jacket2")line(coax(.3),1.13);
if(part=="tap")tap();
if(part=="wire")wire();
if(part=="band1")band(47);
if(part=="band2")band(76);
if(part=="pipe")difference(){ax(0,tube,16,0);ax(-1,tube+1,14,0);}
if(part=="data"){for(i=[0:3])echo(str("W",i),path(i));echo("C",coax());echo("C2",coax(.30));}
