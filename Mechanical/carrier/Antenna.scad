// Mesh Tube SERVICE • fit revision 2. All units mm. X starts at the lower end of the pipe.
// "print" exports the PETG piece flat. Other options use installed coordinates.
// With use <Antenna.scad>, call upper(), jpole(), feed() or rf_assembly().
part="print"; // [print,layout,wire,feed,clearance]
$fn=56;
module rf_profile(x0,x1,outline) {
    multmatrix([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(x1-x0) polygon(outline);
}
module rf_key(play=.35){
    translate([0,0,-13]) linear_extrude(6)
    offset(delta=play) polygon([[227,-1.65],[232,-1.65],[237,-3.15],[239,-3.15],[239,3.15],[237,3.15],[232,1.65],[227,1.65]]);
}
module rf_support(x,small=false,bore=2.20) {
    difference() {
        rf_profile(x-2,x+2,[[-4.45,-11.9],[4.45,-11.9],[7.2,-9.15],[7.2,-6.8],[12.85,-1.15],[12.85,1.15],[5.5,2.2],[1.2,2.2],[1.2,12.85],[-1.2,12.85],[-1.2,2.2],[-5.5,2.2],[-12.85,1.15],[-12.85,-1.15],[-7.2,-6.8],[-7.2,-9.15]]);
        for(y=(small?[3]:[-3,3]))
            translate([x-3,y,0]) rotate([0,90,0]) cylinder(d=bore,h=6);
    }
}
module upper(play=.35,bore=2.20) {
    color("#29516d") union(){
        difference() {
            translate([231.23,-4.5,-11.95])cube([243.77,9,3.2]);
            rf_key(play);
        }
        rf_support(268,false,bore);
        rf_support(305,false,bore);
        rf_support(461,true,bore);
    }
}
// 250 and 85 mm are outside axial spans from the bottom centerline.
// Centerline bend radius 2 mm. Right-hand post only carries the long leg.
module jpole(stub=85) {
    assert(stub>75 && stub<=90);
    color("#cf7237") union() {
        for(i=[-1,1]){
            translate([234-.01,i*3,0])rotate([0,90,0])cylinder(d=1.5,h=(i>0?248:stub-2)+.01);
            translate([234,i,0])rotate([0,0,i>0 ? 90 : 180])
                rotate_extrude(angle=90) translate([2,0]) circle(d=1.5,$fn=32);
        }
        translate([232,1.01,0])rotate([90,0,0])cylinder(h=2.02,d=1.5);
    }
}
module rf_segment(a,b,d) {
    hull(){ for(p=[a,b])translate(p)sphere(d=d,$fn=18); }
}
// E80 jack centres are provisional. Plug top is 2.20 mm from
// the -1.58 mm shelf, with a second 2.50 mm case as an optional input.
// The lead rises gently to cross the antenna tap.
// The last 7.87 mm is a prepared end. Braid attaches to the short leg.
module jacket(mated=2.20) {
    lift=mated-2.20;
    a=24;
    r=7;
    xc=233;
    straight=(xc-215.72-r*sin(a))/cos(a);
    yc=-4.84-straight*sin(a)+r*cos(a);
    color("#f0efdc") union(){
        translate([215.72,-4.84,-.64])cylinder(d=3.0,h=1.26+lift);
        translate([215.72,-4.84,lift])rotate([0,0,-a])translate([0,-.96,-.6])cube([3.65,1.92,1.18]);
        pts=concat([for(j=[0:10])let(t=j/10)
             [215.72+straight*t*cos(a),-4.84-straight*t*sin(a),lift+(1.08-lift)*(1-cos(180*t))/2]],
             [for(k=[1:23])let(q=-90-a+(90+a)*k/23)
             [xc+r*cos(q),yc+r*sin(q),1.08]]);
        for(j=[0:len(pts)-2])rf_segment(pts[j],pts[j+1],1.13);
    }
}
module feed() {
    jacket();
    // Metal shapes are illustrative, not strip dimensions.
    color("#eeebe4")rf_segment([240,-4.88,1.08],[240,2.1,1.08],.56);
    color("#aab0b9")rf_segment([240,-4.87,.74],[240,-3,.68],.88);
    color("#d48339")rf_segment([240,2,1.08],[240,3,.75],.32);
    for(i=[-1,1])color("#bfc4c7")translate([240,3*i,.72])sphere(d=1.35);
}
module rf_assembly(){upper();jpole();feed();}
if(part=="print")translate([-231.23,0,11.95])upper();
if(part=="layout")rf_assembly();
if(part=="wire")jpole();
if(part=="feed")feed();
if(part=="clearance"){
    intersection(){upper();union(){jpole();feed();}}
    intersection(){jpole();jacket();}
    difference(){
        rf_assembly();
        translate([200,0,0])rotate([0,90,0])cylinder(d=28,h=295,$fn=128);
    }
}
