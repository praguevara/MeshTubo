// MeshTubo solar tube: bracket, battery holder and caps. All dimensions in mm.
// The one-piece bracket with a flat panel tray and side cable entry follows
// the idea of Karman's Tube Solar (Carlos Sancho, karman.cc). New geometry.
// Axes: z up along the tube, +y toward the panel, -y toward the post.
part = "assembly"; // [assembly,inside,bracket,holder,bottom,top,ring,standoff,panel-holder]

/* [Tube] */
tube_od   = 32;    // nominal pressure pipe
bore_min  = 27.2;  // 2.4 wall. The 1.6 and 1.9 walls have more room
tube_len  = 500;

/* [Panel] */
panel_l = 165;     // along the slope
panel_w = 65;
panel_t = 3;
tilt    = 60;      // above horizontal

/* [Battery] */
cell = "21700";    // [18650,21700,pouch]
pouch = [25,5,102];// largest pouch: width, thickness, length

/* [Antenna] */
connector = "sma"; // [none,sma,n]

/* [Fits] */
cap_id    = 32.6;  // caps slide over the pipe. Check with part="ring"
sleeve_id = 32.7;  // closed by a hose clamp

$fn = 96;
e = 0.01;

// ---------------------------------------------------------------- bracket
wall   = 2.8;
sr     = sleeve_id/2 + wall;      // sleeve outside radius
sh     = 92;                      // sleeve height
plate  = 2;
pocket = [panel_w+1, panel_l+1];
pw     = pocket[0]+4;             // tray width including side lips
pl     = pocket[1]+4;
rib_x  = 13;
rib_t  = 2.4;
reach  = pl*cos(tilt);
rise   = pl*sin(tilt);
y_top  = 18;                      // tray underside at its top edge
hole_z = 69;                      // panel cable hole above bracket base
clamp_z = 76;                     // hose clamp that grips the pipe
band   = [14,4];                  // passage for 9-12 wide clamps or ties
saddle_h = 18;
saddle_z = [0,47];
saddle_w = 34;
vee    = 120;                     // included angle, round posts 25-65

module tray_frame() translate([0,y_top+reach,0]) rotate([0,0,180])
    multmatrix([[1,0,0,0],[0,cos(tilt),-sin(tilt),0],[0,sin(tilt),cos(tilt),0],[0,0,0,1]])
    children();                   // local x across, y up the slope, z outward

module house(w,h) polygon([[-w/2,0],[w/2,0],[w/2,h-w*.6],[0,h],[-w/2,h-w*.6]]);

module tray() difference() {
    tray_frame() difference() {
        translate([-pw/2,-8,0]) cube([pw,pl+8,plate+2]);
        // pocket open at the top edge
        translate([-pocket[0]/2,2,plate]) cube([pocket[0],pl,5]);
        // drains through the bottom lip
        for (x=[-22,0,22]) translate([x-4,-9,plate]) cube([8,12,5]);
        // cable window in the middle, two more to save plastic
        for (y=[18,64,112]) translate([0,y,-1]) linear_extrude(9) house(20,42);
        // wing openings
        for (s=[-1,1], y=[14,48,82,116])
            translate([s*24.5,y,-1]) linear_extrude(9) house(11,28);
    }
    translate([-100,-200,-50]) cube([200,500,50]);
}

module ribs() for (s=[-1,1]) translate([s*rib_x-rib_t/2,0,0])
    rotate([90,0,90]) linear_extrude(rib_t) difference() {
        polygon([[8,0],[y_top+reach+.5,0],[y_top+.5,rise],[8,rise]]);
        // one large triangular opening, no flat roof to bridge
        polygon([[25,7],[y_top+reach-14,7],[25,7+(y_top+reach-39)*tan(tilt)]]);
    }

module saddle(z) {
    depth = saddle_w/2/tan(vee/2);
    back  = sr+2+band[1]+3.5;     // V root
    difference() {
        union() {
            translate([-saddle_w/2,-back-depth,z]) cube([saddle_w,back+depth-8,saddle_h]);
            if (z>0) hull() {     // printable underside
                translate([-saddle_w/2,-back-depth,z]) cube([saddle_w,back+depth-8,e]);
                translate([-saddle_w/2+8,-sr+4,z-back-depth+sr-5]) cube([saddle_w-16,2,e]);
            }
        }
        translate([0,-back,z-60]) linear_extrude(120)
            polygon([[0,0],[-50,-50/tan(vee/2)],[50,-50/tan(vee/2)]]);
        translate([-50,-sr-2-band[1],z+(saddle_h-band[0])/2]) cube([100,band[1],band[0]]);
    }
}

module bracket() difference() {
    union() {
        cylinder(r=sr,h=sh);
        tray();
        ribs();
        for (z=saddle_z) saddle(z);
    }
    translate([0,0,-1]) cylinder(d=sleeve_id,h=sh+2);
    translate([0,0,-e]) cylinder(d1=sleeve_id+1.6,d2=sleeve_id,h=1);
    // above the sleeve the ribs and tray stay clear of the pipe
    translate([0,0,sh-e]) cylinder(d=tube_od+2,h=100);
    // hose clamp channel, also frees the slit collar from the ribs
    difference() {
        union() {
            translate([0,0,clamp_z]) cylinder(r=sr+band[1],h=sh-clamp_z);
            translate([0,0,sh-e]) cylinder(r1=sr+band[1],r2=tube_od/2+1,h=8);
        }
        translate([0,0,clamp_z-1]) cylinder(r=sr,h=sh-clamp_z+1);
    }
    for (a=[0,90]) rotate(a) translate([-30,-.8,clamp_z-3]) cube([60,1.6,40]);
    // panel cable, drill the pipe through this
    translate([0,0,hole_z]) rotate([-90,0,0]) rotate(180) { cylinder(d=7,h=30);
        translate([0,0,15]) linear_extrude(15) polygon([[-2.5,2.4],[2.5,2.4],[0,5]]); }
    // side openings in the sleeve
    for (a=[0,180]) rotate(a) translate([10,0,22]) rotate([90,0,90])
        linear_extrude(20) house(17,40);
}

// ---------------------------------------------------------------- holder
hr   = bore_min/2-.3;             // largest radius of any holder
foot = 8;                         // height of the foot
end  = 2.4;
cr   = cell=="21700" ? 10.95 : 9.55;       // seat radius with sleeve allowance
ci   = cell=="21700" ? 74 : cell=="18650" ? 72 : pouch[2]+2; // inside length
co   = -(hr-1.6-cr);              // cell sits low, wires run above
hl   = foot+ci+2*end;

module bar(h) cylinder(r=hr,h=h);
gap    = 10;                      // from holder to board
board_y = -3;                      // back face of the board
module holder() {
    if (cell=="pouch") pouch_holder(); else round_holder();
    board_rest();
}
// The board's lower end stands on this ledge. A small tie through its hole and this one holds it.
module board_rest() intersection() {
    difference() {
        translate([.75-3,0,hl]) rotate([90,0,90]) linear_extrude(6)
            polygon([[-14,-end],[-9,-end],[-9,0],[board_y+1.5,gap-2.6],[board_y+1.5,gap],
                     [board_y,gap],[board_y,gap+7],[board_y-3,gap+7],[-14,gap-4]]);
        translate([.75,5,hl+gap+2.7]) rotate([90,0,0]) cylinder(d=3.2,h=30,$fn=24);
    }
    bar(hl+40);
}

// Both ends are open around the cell axis for its vent, tabs and wires.
module end_openings() translate([0,co,foot-e]) {
    cylinder(r=8.2,h=hl);
    translate([-8.2,0,0]) cube([16.4,30,hl]);
}
module feet() intersection() {
    difference() {
        union() {
            cylinder(r=10.8,h=foot+e);
            translate([0,0,foot-hr+10.8]) cylinder(r1=10.8,r2=hr,h=hr-10.8+e);
        }
        translate([0,0,-1]) cylinder(r=8.2,h=foot+3);
        translate([-20,3,-1]) cube([40,20,foot+3]);
    }
    bar(foot+1);
}
module holder_cuts() {
    // nothing above the walls, so the end plates print without support
    translate([-20,3,-1]) cube([40,20,hl+2]);
    // tie or tape passages
    for (z=[foot+end+12, foot+end+ci-16]) translate([0,0,z]) difference() {
        cylinder(r=hr+1,h=5);
        translate([0,0,-1]) cylinder(r=hr-.8,h=7);
    }
    // link holes for the electronics carrier, plus a pull cord
    for (x=[-10.5,10.5]) translate([x,-3,hl-end-1]) cylinder(d=2.2,h=5,$fn=24);
}
module round_holder() difference() {
    union() {
        difference() {
            translate([0,0,foot]) bar(ci+2*end);
            translate([0,co,foot+end]) cylinder(r=cr,h=ci);
            // open above the cell centre
            translate([-20,co+1.5,foot+end]) cube([40,30,ci]);
            // openings under the cell
            for (z=[foot+end+22]) translate([0,-5,z]) rotate([90,0,0])
                linear_extrude(20) translate([0,0]) house(12,ci-44);
        }
        feet();
    }
    holder_cuts();
    end_openings();
}
module pouch_holder() difference() {
    union() {
        difference() {
            translate([0,0,foot]) bar(ci+2*end);
            translate([-20,-pouch[1]/2,foot+end]) cube([40,30,ci]);
            // hollow keel
            translate([0,0,foot+end]) intersection() {
                translate([-6,-20,6]) cube([12,20-pouch[1]/2-1.6,ci-12]);
                cylinder(r=hr+1,h=ci);
            }
        }
        feet();
    }
    holder_cuts();
    pouch_ends();
}
module pouch_ends() {
    translate([-8.2,-pouch[1]/2,-1]) cube([16.4,30,foot+end+1.01]);
    translate([-20,-pouch[1]/2,hl-end-1]) cube([40,30,end+2]);
}

// ---------------------------------------------------------------- caps
cap_w = 3.2;
cap_r = cap_id/2+cap_w;
pad   = 14;                       // gives the snap tongues their length
snap_z = 13;                      // 6 mm holes in the pipe, from its end
snap_t = 1.4;
// Two spring tongues carry round studs that click into holes in the pipe. Lift both lips to take the cap off.
module tongue_cut(z) for (s=[0,180]) rotate(s) translate([0,-6.2,z]) cube([30,12.4,60]);
module tongues(z0,z1) for (s=[0,180]) rotate(s) {
    intersection() {
        translate([0,-5,z0]) cube([30,10,z1-z0]);
        difference() { union() { cylinder(r=cap_id/2+snap_t,h=z1); translate([0,0,z1-3.2]) cylinder(r1=cap_id/2+snap_t-.2,r2=cap_r,h=2.2); translate([0,0,z1-1]) cylinder(r=cap_r,h=1); }
            translate([0,0,2.4]) cylinder(d1=cap_id-1,d2=cap_id,h=12+e); translate([0,0,14.4]) cylinder(d=cap_id,h=z1); } }   // tapers up to the pipe end, so the root carries less stress
    zs = 2.4+pad+snap_z;
    intersection() { translate([10,0,zs]) rotate([0,90,0]) cylinder(d=5,h=7,$fn=48);
        translate([0,2.8,zs]) rotate([90,0,0]) linear_extrude(5.6) polygon([[14.7,-3],[14.7,-.8],[16.4,2.9],[17,2.9],[17,-3]]); }
}
// Permanently vented: rain running down the pipe drains between the pads and
// gas from a failed cell leaves through the floor. Insect mesh sits on the pads.
module bottom() difference() {
    union() {
        difference() {
            cylinder(r=cap_r,h=2.4+pad+16);
            translate([0,0,2.4]) cylinder(d=cap_id,h=40);
            translate([0,0,2.4+pad+15]) cylinder(d1=cap_id,d2=cap_id+1.6,h=1+e);
            tongue_cut(3.4);
            translate([-11,-30,2.4]) cube([22,17,60]);       // open back, so the pipe can lie flat on a post
        }
        tongues(2.4-e,2.4+pad+17);
        intersection() {
            for (a=[45:90:359]) rotate(a) translate([8.4,-4.5,2.4-e]) cube([9.2,9,pad+e]);
            cylinder(d=cap_id+1,h=2.4+pad);
        }
    }
    translate([-11,-50,-1]) cube([22,34.1,80]);
    translate([0,0,-1]) { cylinder(d=5,h=5,$fn=32);
        for (a=[0:90:359]) rotate(a) translate([6.5,0,0]) cylinder(d=5.5,h=5,$fn=32);
        translate([0,14,0]) cylinder(d=3.4,h=5,$fn=32); }
}
// Stays on for good: glue it, or use a bought PVC cap. Print with the roof on the bed.
module top() difference() {
    cylinder(r=cap_r,h=3+20);
    translate([0,0,3]) cylinder(d=cap_id,h=40);
    translate([0,0,22]) cylinder(d1=cap_id,d2=cap_id+1.6,h=1+e);
    if (connector=="sma") translate([0,0,-1]) cylinder(d=6.8,h=9);
    if (connector=="n")   translate([0,0,-1]) cylinder(d=16.2,h=9);
}
module ring() difference() {      // print first: fit test, and drill guide for the two snap holes
    cylinder(d=cap_id+5,h=2+snap_z+7);
    translate([0,0,2]) cylinder(d=cap_id,h=40);
    translate([0,0,-1]) cylinder(d=26,h=10);
    translate([-30,0,2+snap_z]) rotate([0,90,0]) cylinder(d=6.1,h=60,$fn=48);
}

// ---------------------------------------------------------------- standoff
// Keeps the pipe 40 mm away from a metal mast that is taller than the antenna. Print two. The pipe and the mast
// each get their own tie or steel band, through their own slot. Origin on the pipe axis, mast toward -y.
so_gap = 40; so_h = 24;
module standoff() difference() {
    linear_extrude(so_h) difference() {
        union() { translate([-13,-24]) square([26,14]); translate([-9,-16-so_gap-2]) square([18,so_gap]);
            polygon([[-9,-38],[-20,-50],[-20,-65],[20,-65],[20,-50],[9,-38]]); }
        circle(d=32.6);
        polygon([[0,-16-so_gap+3],[-40,-16-so_gap+3-40*tan(30)],[-40,-120],[40,-120],[40,-16-so_gap+3-40*tan(30)]]);   // 120 degree V, posts of 25 to 65 mm
        hull() for (y=[-32,-37]) translate([0,y]) circle(d=9,$fn=32);                 // saves plastic
    }
    for (y=[-24.4,-47.6]) translate([-30,y,(so_h-13)/2]) cube([60,3.2,13]);           // up to 12 mm wide bands
}

// ---------------------------------------------------------------- panel holder
// One rigid piece, 15 degrees off upright. The panel slides in from the top: held at the back, both sides and the
// bottom. Two ties hold it to the pipe. Print upright, as supplied. Set panel_l and panel_w for another panel.
ph_a = 15; ph_t = panel_t+.6; ph_w = panel_w+1; ph_o = ph_w/2+2;     // slot depth and width, half outside width
ph_h = panel_l*cos(ph_a)+3; ph_y = 21;                               // height, panel back at the top edge
ph_yb = ph_y+panel_l*sin(ph_a);                                      // panel back at the bottom edge
ph_hole = 51;                                                        // cable hole above the base: base sits at 38
ph_ties = [7, ph_h-36];
module ph_tilt() translate([0,ph_yb,3]) rotate([ph_a,0,0]) children();         // x across, z up the panel, y out
module ph_rib(s) hull() { translate([s*11.6,13]) circle(d=2.8,$fn=24); translate([s*(ph_o*.62),ph_yb+3]) circle(d=2.8,$fn=24); }
module ph_window(w,h) translate([0,60,0]) rotate([90,0,0]) linear_extrude(120) house(w,h);
module panel_holder() difference() {
    union() {
        intersection() {                                             // tray
            ph_tilt() difference() {
                translate([-ph_o,-2.2,-30]) cube([2*ph_o,2.2+ph_t+1.8,panel_l+30]);
                translate([-ph_w/2,0,0]) cube([ph_w,ph_t,300]);
                translate([-ph_w/2+1.8,0,2]) cube([ph_w-3.6,30,300]);
                bays = ph_w>90 ? 5 : 3; bw = (ph_w-4)/bays;          // windows in the back
                for (k=[0:bays-1], z=[8:(panel_l-12)/3:panel_l-40]) translate([-ph_w/2+2+bw*(k+.5),0,z]) ph_window(bw-5,(panel_l-12)/3-6);
            }
            translate([-100,0,0]) cube([200,120,ph_h]);
        }
        difference() {                                               // ribs and saddle, up to the back of the tray
            union() {
                linear_extrude(ph_h) { ph_rib(1); ph_rib(-1); translate([-13,10]) square([26,9]); }
                linear_extrude(2) hull() { ph_rib(1); ph_rib(-1); }
            }
            ph_tilt() translate([-150,-1,-60]) cube([300,200,400]);
        }
    }
    translate([0,0,-1]) cylinder(d=32.6,h=400);
    for (z=ph_ties) translate([-60,20,z]) { cube([120,3.4,10]); translate([0,0,10-e]) rotate([90,0,90]) linear_extrude(120) polygon([[0,0],[3.4,0],[1.7,1.7]]); }
    translate([0,0,ph_hole]) rotate([-90,0,0]) cylinder(d=7,h=26);   // guide for the cable hole
    intersection() { translate([-10,0,0]) cube([20,24,ph_h]);        // lighter saddle
        union() { translate([0,0,24]) ph_window(13,18); for (z=[62:30:ph_h-62]) translate([0,0,z]) ph_window(13,24); } }
    difference() {                                                   // lighter ribs
        for (z=[8:34:ph_h-70]) translate([-100,30,z]) rotate([90,0,90]) linear_extrude(200) translate([0,0]) polygon([[0,0],[60,0],[60,12],[0,26]]);
        ph_tilt() translate([-150,-9,-60]) cube([300,200,400]);
    }
    for (x=[-ph_w/2+9,ph_w/2-9]) translate([x-5,ph_yb-.5,-1]) cube([10,3.4,8]);        // drains
}

// ---------------------------------------------------------------- views
base = 20;                        // bracket base above the pipe end
post  = 40;
board_l = 100;
module extras(outside=true) {     // not printed
    if (outside) {
    color("MidnightBlue") translate([0,0,base]) tray_frame()
        translate([-panel_w/2,2.5,plate]) cube([panel_w,panel_l,panel_t]);
    color("Silver") translate([0,-(sr+2+band[1]+3.5)-post/2/sin(vee/2),-60]) cylinder(d=post,h=250); // ends below the antenna
    }
    if (cell=="pouch") color("Gainsboro") translate([-pouch[0]/2,-pouch[1]/2,foot+end+1]) cube([pouch[0],pouch[1],pouch[2]]);
    else color("LimeGreen") translate([0,co,foot+end+1]) cylinder(d=cell=="21700"?21.2:18.4,h=cell=="21700"?70.2:65);
    translate([0,board_y,hl+gap]) {   // v1.0 board, plugs toward the battery
        color("Green") translate([-10,0,0]) cube([20,1.6,board_l]);
        color("White") { translate([-9.3,1.6,0]) cube([7.4,6.1,11.5]); translate([3.4,1.6,0]) cube([5.9,4.8,7.6]); }
        color("Silver") { translate([-9,1.6,47]) cube([13,2.5,13]); translate([-8,1.6,69]) cube([16,3,26]); }
    }
    feed = tube_len-3-73;             // antenna: 73 mm wire above, 82 mm sleeve below
    color("Chocolate") translate([0,0,feed]) { cylinder(d=2,h=73); translate([0,0,-82]) cylinder(d=8,h=82); }
    color("DimGray") translate([0,0,hl+gap+board_l-8]) cylinder(d=2,h=feed-82-(hl+gap+board_l-8));
}
module assembly() {
    color([.95,.95,.92,.3]) difference() { cylinder(d=tube_od,h=tube_len);
        translate([0,0,-1]) cylinder(d=28.2,h=tube_len+2); }
    color("DarkOrange") translate([0,0,base]) bracket();
    color("SteelBlue") holder();
    color("DimGray") translate([0,0,-2.4-pad]) bottom();
    color("DimGray") translate([0,0,tube_len+3]) rotate([180,0,0]) top();
    extras();
}
if (part=="standoff") standoff();
if (part=="panel-holder") panel_holder();
if (part=="assembly") assembly();
if (part=="inside") {
    color("White") difference() { cylinder(d=tube_od,h=tube_len);
        translate([0,0,-1]) cylinder(d=28.2,h=tube_len+2);
        translate([-50,0,-1]) cube([100,100,tube_len+2]);
        translate([-50,-2,-1]) cube([50,100,tube_len+2]); }
    color("SteelBlue") holder();
    color("DimGray") translate([0,0,-2.4-pad]) bottom();
    color("DimGray") translate([0,0,tube_len+3]) rotate([180,0,0]) top();
    extras(false);
}
if (part=="bracket")  bracket();
if (part=="holder")   holder();
if (part=="bottom")   bottom();
if (part=="top")      top();
if (part=="ring")     ring();
