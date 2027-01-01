// MeshTubo pull-out frame: battery clip, board tray, antenna mast and centring rings, for the v1.0 board. mm.
// Axes as in Tube.scad: z up from the pipe's bottom end, +y toward the cable hole. The antenna is on the axis.
part = "all";      // [all,battery,tray,mast,ring,tipring]
print = false;     // true turns each part the way it is printed
env  = 12.7;       // rigid radius. Leaves room in a 26.2 bore, the thickest wall a PN16 pipe may have
reach= 14.1;       // how far the spring fingers reach, for bores up to 28
rr   = 14.5;       // how far the antenna rings reach
cr   = 10.95;      // 21700 cells up to 21.7 mm
z_in = 10.4; ci = 74; z_cap = z_in+ci+2.4;      // cell space and its upper wall
z_j  = 94;         // battery clip meets tray
z_b  = 96.8;       // lower edge of the board, which is 100 long
z_t  = 197.5;        // tray meets mast
z_s  = 342;        // lower end of the 82 mm antenna tube
back = -3;         // back face of the board
wire = 2.0;        // antenna wire
$fn = 96; e = .01;

module box(x0,x1,y0,y1,z0,z1) translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
module inside(r=env) intersection() { children(); translate([0,0,-5]) cylinder(r=r,h=600); }
module side(a) mirror([a<0?1:0,0,0]) children();
// Spring finger. The free tip points to -z when dir=-1. L long, 4 wide, 1.25 thick.
module finger(z,dir=1,base=env,L=24) translate([0,0,z]) scale([1,1,dir]) intersection() {
    translate([0,2,0]) rotate([90,0,0]) linear_extrude(4)
        polygon([[base-1.6,-2],[base,-2],[base,0],[reach,L*.80],[reach,L*.84],[base,L],[base-.9,L],[reach-1.25,L*.82],[base-1.25,0]]);
    translate([0,0,-5]) cylinder(r=reach,h=60);
}
module finger_gap(z,dir=1,L=24,deep=3.5) translate([0,0,z]) scale([1,1,dir]) box(env-deep,env+3,-2.5,2.5,0,L+1.5);
// Buckle: a rail between two spring arms that click into side windows. Squeeze the arms to open it. No screws.
// zt = tip, zr = root of the arms
module buckle(zt,zr) { box(-3.7,3.7,-9.5,-6.4,zt,zr);
    for (a=[-1,1]) side(a) translate([0,-6.4,0]) rotate([90,0,0]) linear_extrude(3.1)
        polygon([[4.9,zr+e],[4.9,zt+.3],[6,zt+.3],[7.5,zt+2.8],[7.5,zt+3.6],[6.5,zt+3.8],[6.5,zr+e]]); }
module pocket(z0,z1) box(-6.75,6.75,-9.75,-6.15,z0,z1);          // 0.25 of room on every side
module mouth(z,dir) translate([0,-7.95,z]) scale([1,1,dir]) translate([0,0,-.4]) linear_extrude(.5,scale=[14.2/13.5,4.2/3.6]) square([13.5,3.6],center=true);
module windows(zt) for (a=[-1,1]) side(a) box(6.7,20,-9.75,-6.15,zt+.8,zt+4.1);
t1 = z_j-6.9;  r1 = 110;     // buckle between battery clip and tray
t2 = z_t-22;   r2 = z_t;     // buckle between tray and mast

module battery() difference() {
    union() {
        difference() {
            inside() translate([0,0,8]) cylinder(r=env,h=z_cap-8);
            translate([0,0,z_in]) cylinder(r=cr,h=ci);
            // open front. Two pairs of arms close past the middle and hold the cell
            rotate([90,0,90]) translate([0,0,-20]) linear_extrude(40) polygon([[30,7],[4.2,7],[4.2,24],[2.1,26.1],[2.1,31],[0,31],[0,58],[4.2,62.2],[4.2,76],[0,80.2],[0,z_cap+1],[30,z_cap+1]]);
            translate([0,0,7]) cylinder(r=8.2,h=3.5); box(-8.2,8.2,0,30,7,z_in+e);     // lower tab and vent
            box(-8.2,8.2,-4.6,30,z_in+ci-e,z_cap+1);                                    // upper tab
        }
        // foot, narrow where the cap screws come in
        intersection() { difference() { union() { cylinder(r=10.8,h=8+e); translate([0,0,8-env+10.8]) cylinder(r1=10.8,r2=env,h=env-10.8+e); }
            translate([0,0,-1]) cylinder(r=8.2,h=12); box(-20,20,3,30,-1,12); } inside() cylinder(r=env,h=9); }
        // socket for the tray, and the slot for the lower edge of the board
        inside() box(-8.5,8.5,-env,-4.6,z_cap-2.4,z_j);
        translate([-1.3,0,0]) rotate([90,0,90]) linear_extrude(4.1)
            polygon([[-4.7,88.5],[0,93.2],[0,z_b+1.5],[-1.1,z_b+1.5],[-1.1,z_b],[-3.2,z_b],[-3.2,z_b+1.5],[-4.2,z_b+1.5],[-4.7,z_b-1]]);
    }
    pocket(z_cap,z_j+1); mouth(z_j,1); windows(t1);
    inside(11.4) box(-4,4,-12,-9,z_cap+2,z_j+1);                                          // room for the deeper rail of the tray
    translate([0,-20,3.5]) rotate([-90,0,0]) cylinder(d=3.2,h=20,$fn=32);               // pull cord
    for (a=[-1,1]) side(a) difference() { finger_gap(31,1,24,3); }
    translate([0,0,z_in]) cylinder(r=cr,h=ci);
}
module battery_all() { battery(); for (a=[-1,1]) side(a) difference() { finger(31); translate([0,0,z_in]) cylinder(r=cr,h=ci); } }

module tray() {
    difference() {
        union() {
            difference() {
                inside() union() {
                    difference() { translate([0,0,z_j]) cylinder(r=env,h=z_t-z_j); translate([0,0,z_j-1]) cylinder(r=11.3,h=z_t); box(-20,20,-.5,30,z_j-1,z_t+1); }
                    for (a=[-1,1]) side(a) { box(10.35,env,-5.5,-.5,z_j,z_t);
                        // finger root, sloped so it prints without support
                        translate([10.35,0,0]) rotate([90,0,90]) linear_extrude(env-10.35) polygon([[-3,z_t],[-.6,186.5],[5.2,180.7],[5.2,174],[.2,174],[.2,147],[-3,144]]); }
                    box(-8.5,8.5,-env,-5.1,z_j,z_t);
                    box(-3.2,-1.2,-5.3,back-.1,z_b+3,z_t); box(2,4.2,-5.3,back-.1,z_b+3,z_t);  // rests behind the board
                }
                pocket(z_j-1,z_t+1); mouth(z_t,1); windows(t2);
                for (a=[-1,1]) side(a) box(4.4,7.1,-20,-5.95,z_j-1,r1-3);   // the arms stand free here, or they would print fused to the tray
                translate([-20,0,z_b]) rotate([90,0,90]) linear_extrude(11) polygon([[back-.2,27],[-.4,24.2],[30,24.2],[30,42],[back-.2,42]]);   // sensor plug
            }
            buckle(t1,r1-3+e); box(-3.7,3.7,-9.9,-6,z_j,r1); inside(11.15) box(-3.7,3.7,-12,-9,z_cap+2.4,z_j+3); box(-6.9,6.9,-9.9,-6,r1-3,r1);
        }
        for (a=[-1,1]) side(a) rotate(12) { finger_gap(174,-1,24,2.6); box(9,20,-1,6,148.5,174); }
    }
    // turned a little to the front, so they push the frame back and keep room for the wires
    for (a=[-1,1]) side(a) rotate(12) finger(174,-1);
}

module mast() difference() {
    union() {
        buckle(t2,r2);
        box(-6.5,6.5,-9.5,-1.3,z_t,z_t+6); box(1,8,-9.5+4,0,z_t,z_t+6);
        box(1,8,-1.05,0,z_t-2.2,z_t+1);                                      // holds the upper edge of the board
        box(-4.5,4.5,-9.5,-7.9,z_t,z_s+14);
        box(-1.2,1.2,-9.5,-1.5,z_t,z_s+14);
        translate([0,0,z_t]) linear_extrude(z_s-z_t) polygon([[-1.2,-3.4],[1.2,-3.4],[2.2,-2.2],[2.2,0],[-2.2,0],[-2.2,-2.2]]);
        for (z=[215,255,295]) translate([0,0,z]) linear_extrude(6) polygon([[-2.2,-1],[2.2,-1],[2.2,1.1],[.85,1.1],[.85,.7],[-.85,.7],[-.85,1.1],[-2.2,1.1]]);
        box(-5.9,5.9,-9.5,1.2,z_s-4,z_s+14);                                // clip for the antenna tube
    }
    translate([0,0,z_t-1]) { cylinder(d=2.2,h=z_s); }
    box(-.85,.85,0,5,z_t-1,z_s+1);
    translate([0,0,z_s]) cylinder(r=4.1,h=20);
    translate([0,0,z_s-5]) { cylinder(r=1.6,h=10); box(-1.6,1.6,0,5,-0,6); }
    // groove for a cable tie, so the antenna comes out with the frame and does not pull on its plug
    translate([0,0,z_s+5]) difference() { box(-10,10,-12,1.8,0,3.4); box(-5.1,5.1,-8.6,2,-1,5); }
}
module spacer(bore,hub,split=false) difference() {
    intersection() { rotate_extrude() polygon([[0,0],[rr-.5,0],[rr+.1,.6],[rr+.1,4.4],[rr-.5,5],[0,5]]);
    union() {
        cylinder(d=hub,h=5);
        for (a=[0:120:359]) rotate(a) linear_extrude(5) for (i=[0:13]) hull() for (j=[i,i+1]) let(t=j/14, r=hub/2-.8+(rr-.6-hub/2+.8)*sin(90*t)) rotate(125*t) translate([r,0]) circle(d=1.2,$fn=16);
    } }
    translate([0,0,-1]) cylinder(d=bore,h=8);
    if (split) rotate(100) translate([0,-.75,-1]) cube([hub/2+.6,1.5,8]);   // lets the ring open and grip the tube
}
module ring()    spacer(7.9,11.4,true);       // on the antenna tube
module tipring() spacer(wire+.4,6);    // on the antenna wire

if (print) {
    if (part=="battery") battery_all();
    if (part=="tray")    translate([0,0,z_t]) rotate([180,0,0]) tray();
    if (part=="mast")    translate([0,0,9.5]) rotate([90,0,0]) translate([0,0,-z_t]) mast();
    if (part=="ring")    ring();
    if (part=="tipring") tipring();
} else {
    if (part=="all"||part=="battery") color("DarkOrange") battery_all();
    if (part=="all"||part=="tray")    color("SteelBlue") tray();
    if (part=="all"||part=="mast")    color("DarkOrange") mast();
    if (part=="all"||part=="ring")    color("SteelBlue") for (z=[362,410]) translate([0,0,z]) ring();
    if (part=="all"||part=="tipring") color("SteelBlue") translate([0,0,455]) tipring();
}
