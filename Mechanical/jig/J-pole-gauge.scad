// MeshTubo RN1 bench gauge. Millimetres. Print bottom flat.
// Cold check and mark only. Remove before soldering or RF tests.
// Bend datum X=0 is the centre of the transverse wire at its base.
// Positive Y = long wire. Both channels are open for trim allowance.
$fn=64;
gap=1.80;     // nominal 1.50 mm wire, 0.15 mm lateral play each side
floorZ=2.2;
height=3.45;
module channel() {
 union(){
  translate([-gap/2,-1])square([gap,2]);
  for(side=[-1,1]) {
   translate([2,side*1])intersection(){
    difference(){circle(r=2+gap/2);circle(r=2-gap/2);}
    translate([-4,side<0?-4:0])square(4);
   }
   translate([2,3*side-gap/2])square([103,gap]);
  }
 }
}
difference(){
 translate([-5,-10,0])cube([107,20,height]);
 translate([0,0,floorZ])linear_extrude(3)channel();
 // Push through from below to lift the wire straight out.
 translate([43,-6,-1])linear_extrude(6)offset(r=2)translate([2,2])square([10,8]);
 // Full-depth sight grooves on both outer rails at feed point.
 for(s=[1,-1]) translate([8,s*7.2,3.55])cube([.55,6.4,2.1],center=true);
 // One sight groove at the nominal end of the shorter leg.
 translate([85,-7.2,3.55])cube([.55,6.4,2.1],center=true);
 // Plus marker beside the longer leg, one transverse bar on the short side.
 for(s=[1,-1])translate([23,s*7,3.55])cube([5,.85,1.8],center=true);
 translate([23,7,3.55])cube([.85,4,1.8],center=true);
}
