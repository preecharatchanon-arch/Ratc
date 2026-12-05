// V4 dry bench alignment fixture: use a printed dummy, not a wearable optic.
// Export: openscad -o holder.stl -D 'part="holder"' alignment_fixture.scad
//         openscad -o dummy.stl -D 'part="dummy"' alignment_fixture.scad
$fn=160;
part="holder";
clear_window=38.4;
dummy_diameter=42;
diametral_clearance=0.40;
rim_diameter=52;
key_width=4;
key_clearance=0.36;

module annulus(outer_d,inner_d,h) {
    difference() {
        cylinder(d=outer_d,h=h);
        translate([0,0,-0.1]) cylinder(d=inner_d,h=h+0.2);
    }
}

module holder() {
    difference() {
        union() {
            annulus(rim_diameter,clear_window,3);
            translate([0,0,3]) annulus(rim_diameter,dummy_diameter+diametral_clearance,3.5);
            // Three seating pads on the non-optical rim.
            for (theta=[0,120,240])
                rotate([0,0,theta]) translate([20.25,0,2.95]) cylinder(d=1.6,h=0.7);
            // Bench mounting ears.
            for(x=[-29,29]) translate([x,0,0]) cylinder(d=12,h=3);
            for(x=[-26,26]) translate([x-3,-4,0]) cube([6,8,3]);
        }
        // Unique angular key and finger access slots in the upper rim.
        translate([-(key_width+key_clearance)/2,19,3.1])
            cube([key_width+key_clearance,9,4]);
        for(theta=[45,225])
            rotate([0,0,theta]) translate([20,-4,4.15]) cube([8,8,3]);
        for(x=[-29,29]) translate([x,0,-.1]) cylinder(d=3.5,h=3.2);
    }
}

module dummy() {
    difference() {
        union() {
            cylinder(d=dummy_diameter,h=2);
            translate([-key_width/2,19.7,0]) cube([key_width,5.3,2]);
        }
        // Nine shallow fiducial recesses to mark and image with a camera.
        for(p=[[0,0],[-12,0],[12,0],[0,-12],[0,12],[-8,-8],[8,8],[-8,8],[8,-8]])
            translate([p[0],p[1],1.55]) cylinder(d=1,h=0.6);
    }
}

if(part=="holder") holder();
else if(part=="dummy") dummy();
else assert(false,"part must be holder or dummy");
