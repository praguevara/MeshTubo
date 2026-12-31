// MeshTubo 32 | captive rail bench concept | dimensions mm
part="assembly"; // [assembly,beam,rail,saddle,coupon,upper,lower,back1,back2,panel,frame,tube,mast,keytest,cap]
$fn=80;
width=136; height=110; thick=3; slotH=thick+1.2;
r=16.5; // PVC radius + fitted liner
Y=84; H=130; s=sqrt(.5); e=height/2+.6; hb=e+7.7; key=e-5.8;
pitch=46; // pole and tube centre distance with two .5 liners
module slab(x,y,z,a,b,c){translate([x,y,z])cube([a,b,c],center=true);}
module face(){multmatrix([[-1,0,0,0],[0,-s,s,Y],[0,s,s,H],[0,0,0,1]])children();}
module pass(y,z){slab(0,y,z,42,3,6.2);}
module pin(x,y,z,d,h){translate([x,y,z]) cylinder(d=d,h=h,center=true);}
module limb(a,b,d){hull() for(p=[a,b])translate([0,p[0],p[1]])rotate([0,90,0])cylinder(d=d,h=12,center=true,$fn=32);}
function root(a)=[Y-s*(a+2.55),H+s*(a-2.55)];
module bracket(){
 difference(){
  union(){
   face(){
    slab(0,0,-2.5,12,2*(hb+5.4),5);
    for(g=[-1,1])slab(0,g*key,.7,12,5.6,2.2);
   }
   for(g=[-1,1]){
    limb([21,108+g*31],root(g*45),4.6);
    slab(0,19,108+g*31,12,12,15);
   }
   limb([18,78],[18,138],4.6);
   limb([21,77],root(8),4.0);
  }
  cylinder(r=r,h=220);
  for(g=[-1,1]){
   pass(20,108+31*g);
   face()pin(0,g*hb,0,3.55,32);
  }
 }
}
module rail(){
 a=width/2+.6;
 difference(){
  union(){
   slab(0,e-2.9,1.3,2*a+4,10.6,2.6);
   slab(0,e+1.2,(4.6+slotH)/2,2*a+4,2.4,4.6+slotH);
   for(g=[-1,1]){
    slab(g*(a+1),e-2.9,3.3,2,10.6,6.6);
    // short front retaining lips, 2 mm nominal overlap
    for(x=[24,56])slab(g*x,e-.1,3.6+slotH,17,5,2);
   }
   slab(0,e-5.8,1.3,19,12,2.6);
   hull(){slab(0,e+1,2.25,18,2,4.5);pin(0,hb,2.25,10.6,4.5);}
  }
  slab(0,key,1,12.6,6.2,8);
  pin(0,hb,2,3.55,15);
  translate([0,hb,2.8])cylinder(h=2,d1=3.55,d2=7.55);
 }
}
module saddle(){
 difference(){
  slab(0,pitch/2,0,19,20,28.6);
  for(y=[0,pitch])pin(0,y,0,2*r,38);
  for(z=[-8.5,8.5])pass(21,z);
  pass(pitch-21,0);
 }
}
// Nominal 38 OD cap, face Z=-3. Fork restrains axial travel after 0.5 mm.
// Open front allows fitting from mast side before mounting. Gland radius <=11.
module keeper(){
 slab(0,-22.3,12.25,12,4.6,39.5);
 for(g=[-1,1]){
  hull(){slab(g*4,-22.3,-5.5,4,4.6,4);slab(g*14.75,-9,-5.5,5,4,4);}
  slab(g*14.75,-3.5,-5.5,5,15,4);
 }
}
module rear(z){translate([0,0,z])rotate(180)saddle();if(z==45)keeper();}
if(part=="service")translate([0,23,59.3])rotate([180,0,0])translate([0,46,0])rear(45);
module test(){intersection(){rail();slab(24,e,4,16,30,16);}}
module keyed(){intersection(){rail();slab(0,e,4,20,32,16);}}
module assembly(){
 color("Teal")bracket();
 color("DarkSlateGray")for(g=[0,180])face()rotate(g)rail();
 color("MidnightBlue")face()slab(0,0,3.2+thick/2,width,height,thick);
 color("SlateGray")for(z=[45,190])rear(z);
 color("WhiteSmoke")cylinder(r=16,h=488);
 color("Silver")translate([0,-pitch,0])cylinder(r=16,h=210);
}
if(part=="assembly")assembly();
if(part=="beam")translate([190,-10,6])rotate([0,-90,0])bracket();
if(part=="rail")translate([0,-e,0])rail();
if(part=="coupon")translate([-24,-e,0])test();
if(part=="keytest")translate([0,-e,0])keyed();
if(part=="saddle")translate([0,-pitch/2,14.3])saddle();
if(part=="frame")bracket();
if(part=="upper")face()rail();
if(part=="lower")face()rotate(180)rail();
if(part=="back1")rear(45);
if(part=="back2")rear(190);
if(part=="panel")face()slab(0,0,3.2+thick/2,width,height,thick);
if(part=="tube")cylinder(r=16,h=488);
if(part=="mast")translate([0,-pitch,0])cylinder(r=16,h=210);
if(part=="cap")translate([0,0,-3])cylinder(r=19,h=23);
