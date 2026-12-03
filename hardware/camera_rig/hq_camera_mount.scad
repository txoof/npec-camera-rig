/* ---------------------------------------------------------------------------
   Raspberry Pi HQ Camera (12 MP, v1.0) mount plate

   Flat plate with four raised posts under the camera board, and a round boss
   on the underside with a bore for a 1/4"-20 heat-set brass insert (standard
   tripod screw).  The camera lies flat in the XY plane, lens up (+Z); the
   tripod screw runs along Z, entering the -Z face (Z0) of the boss.

   Footprint is from the official Raspberry Pi HQ Camera mechanical drawing
   (hq-camera-cs-mechanical-drawing.pdf, datasheets.raspberrypi.com/hq-camera):
   PCB 38 x 38 mm, 1.4 thick, 4 x dia 2.5 holes inset 4.0 from every edge
   (a 30 x 30 pattern).  Back of the board: the FPC connector is 13.97 wide,
   stands 2.75 proud of the board's back face and reaches 5.71 onto the board
   from the cable edge; the flex tail leaves that edge.  Posts are tall
   enough to clear the 2.75; the tail runs out over the plate edge.

   Geometry: origin at the centre of the board in XY.  Z0 is the tripod face
   (bottom of the boss).  The board's cable edge is at -Y, as in the drawing's
   front view.  Lens axis is the board centre (drawing: lens centred).

   Printing: the default view (print_flip = true) turns the part over so the
   four post tops (the M2.5 pilot holes) sit on the XY plane at Z0, centred on
   the origin, with the plate above them and the tripod boss pointing up.  Set
   print_flip = false for the modelled orientation (boss down at Z0).

   Text: the part name and revision are engraved in the boss-side face of the
   plate (facing up in the default print_flip view), outside the boss flare.

   REV 1.0:
     - first version
   --------------------------------------------------------------------------- */

/* [Revision] */
revision      = "RV1.0";
rev_size      = 3;       // cap height, mm  [2:0.5:6]
rev_depth     = 0.8;     // cut depth into the plate top, mm  [0.4:0.1:2]

/* [Label] */
// Boss-side face of the plate (the face the tripod boss grows from), in the -X strip
// outside the boss flare, running along Y; the revision is in the +X strip.  Both
// are mirrored so they read correctly looking at that face.  "" leaves it off.
part_name     = "hq_camera_mount"; // file name without .scad
name_size     = 3.5;     // cap height, mm  [1.5:0.5:4.5]
name_depth    = 0.6;     // cut depth, mm  [0.2:0.1:1.5]

/* [Camera board] */
pcb_w         = 38;      // PCB size, X and Y (drawing)
pcb_t         = 1.4;     // PCB thickness (ghost only)
hole_pitch    = 30;      // 38 - 2 * 4.0 inset (drawing); square pattern
conn_w        = 13.97;   // FPC connector / flex tail width (drawing)
conn_on_board = 5.71;    // how far the connector reaches onto the board (drawing)
conn_h        = 2.75;    // connector height above the board's back face (drawing)

/* [Posts] */
post_od       = 6;       // post outside diameter
post_h        = 5;       // post height above the plate; clears conn_h by post_h - conn_h
post_pilot    = 2.2;     // pilot bore for an M2.5 thread-forming screw (board holes are 2.5)
post_pilot_d  = 8;       // pilot depth from the post top
post_cham     = 1.0;     // 45-deg chamfer skirt at the post base, 0 to disable

/* [Plate] */
plate_w       = 46;      // overall X and Y
plate_t       = 4;       // plate thickness
plate_r       = 3;       // plan-view corner rounding

/* [Tripod mount] */
insert_od     = 9.25;    // measured OD of the brass insert's body (as arducam64_mount)
// How far under the OD to bore.  Heat-set wants ~0.4-0.6, press-fit ~0.05-0.1.
insert_grip   = 0.5;     // [-0.5:0.05:1]
insert_depth  = 13.5;    // bore depth (1/4"-20 heat-set inserts are ~12.7 long)
insert_lead   = 0.8;     // 45-deg lead-in at the mouth
boss_wall     = 5;       // [1.5:0.2:8] minimum material around the bore, and behind it
boss_flare    = 5;       // 45-deg flare where the boss meets the plate

/* [Build Plate] */
copies        = 1;       // [1:200]
plate_gap     = 5;
plate_cols    = 0;       // 0 = auto near-square grid
print_flip    = true;    // true: post tops on the XY plane (Z0); false: boss face on Z0

/* [Preview] */
show_pcb_ghost = false;

/* [Render] */
$fn = $preview ? 32 : 96;
eps = 0.01;

/* [Hidden] */
insert_dia = insert_od - insert_grip;
bore_half  = insert_dia / 2 + insert_lead;
boss_d     = 2 * (bore_half + boss_wall);
boss_h     = insert_depth + boss_wall;          // Z0 .. plate underside
plate_z    = boss_h;
post_z     = plate_z + plate_t;                 // post base
board_z    = post_z + post_h;                   // PCB back face
total_h    = board_z;
half       = hole_pitch / 2;
post_skirt = post_od / 2 + post_cham;
pitch_x    = plate_w + plate_gap;
pitch_y    = plate_w + plate_gap;
grid_cols  = plate_cols > 0 ? plate_cols : ceil(sqrt(copies));
grid_rows  = ceil(copies / grid_cols);
// text sits in the strips beside the boss flare, +X (revision) and -X (name),
// on the boss-side face of the plate, reading along Y
flare_r    = boss_d / 2 + boss_flare;
rev_x      = (flare_r + plate_w / 2) / 2;
rev_len    = len(revision) * rev_size * 0.72;
strip_w    = plate_w / 2 - flare_r;
name_len   = len(part_name) * name_size * 0.72;

echo(str("holes         : ", hole_pitch, " x ", hole_pitch, " mm pattern, PCB ", pcb_w, " square"));
echo(str("boss          : dia ", boss_d, ", ", boss_h, " tall; insert bore dia ", insert_dia,
         " x ", insert_depth, " deep; wall behind bore ", boss_h - insert_depth));
echo(str("back clearance: ", post_h - conn_h, " mm above the connector (", conn_h, ")"));
echo(str("overall height: ", total_h + pcb_t, " mm with the PCB fitted"));
if (post_h - conn_h < 1)
    echo("WARNING: under 1 mm between the connector and the plate - raise post_h");
if (post_skirt + 0.5 > (plate_w - hole_pitch) / 2)
    echo("WARNING: post skirt runs close to the plate edge");
if (rev_size + 0.5 > strip_w || rev_len + 1 > plate_w)
    echo("WARNING: revision text does not fit the strip beside the board");

if (part_name != "" && name_len + 2 > plate_w)
    echo("WARNING: part name does not fit along the plate - reduce name_size");
if (part_name != "" && name_size + 0.5 > strip_w)
    echo("WARNING: part name does not fit the strip beside the boss flare");

// ---------------------------------------------------------------------------

module rrect(w, l, r) {
    offset(r = r) square([w - 2 * r, l - 2 * r], center = true);
}

module base_plate() {
    translate([0, 0, plate_z]) linear_extrude(plate_t) rrect(plate_w, plate_w, plate_r);
}

module boss() {
    cylinder(d = boss_d, h = boss_h - boss_flare + eps);
    translate([0, 0, boss_h - boss_flare])
        cylinder(d1 = boss_d, d2 = boss_d + 2 * boss_flare, h = boss_flare + eps);
}

module post() {
    translate([0, 0, post_z - eps]) {
        cylinder(d = post_od, h = post_h + eps);
        if (post_cham > 0)
            cylinder(d1 = post_od + 2 * post_cham, d2 = post_od, h = post_cham + eps);
    }
}

module posts() {
    for (x = [-1, 1], y = [-1, 1]) translate([x * half, y * half, 0]) post();
}

module pilots() {
    for (x = [-1, 1], y = [-1, 1])
        translate([x * half, y * half, board_z + eps])
            mirror([0, 0, 1]) cylinder(d = post_pilot, h = post_pilot_d + eps);
}

module insert_bore() {
    translate([0, 0, -eps]) {
        cylinder(d = insert_dia, h = insert_depth + eps);
        if (insert_lead > 0)
            cylinder(d1 = insert_dia + 2 * insert_lead, d2 = insert_dia, h = insert_lead + eps);
    }
}

module rev_mark() {
    translate([rev_x, 0, plate_z - eps]) mirror([1, 0, 0]) rotate([0, 0, 90])
        linear_extrude(rev_depth + eps)
            text(revision, size = rev_size, halign = "center", valign = "center");
}

module name_mark() {
    translate([-rev_x, 0, plate_z - eps]) mirror([1, 0, 0]) rotate([0, 0, 90])
        linear_extrude(name_depth + eps)
            text(part_name, size = name_size, halign = "center", valign = "center");
}

module mount() {
    difference() {
        union() {
            boss();
            base_plate();
            posts();
        }
        pilots();
        insert_bore();
        if (revision != "") rev_mark();
        if (part_name != "") name_mark();
    }
}

module pcb_ghost() {
    %union() {
        translate([-pcb_w / 2, -pcb_w / 2, board_z]) cube([pcb_w, pcb_w, pcb_t]);
        // FPC connector under the board (back side), on the cable edge
        translate([-conn_w / 2, -pcb_w / 2 - 1, board_z - conn_h])
            cube([conn_w, conn_on_board + 1, conn_h]);
        // lens barrel, roughly
        translate([0, 0, board_z + pcb_t]) cylinder(d = 36, h = 8);
    }
}

module one() {
    if (print_flip) translate([0, 0, total_h]) rotate([180, 0, 0]) mount();
    else mount();
    if (show_pcb_ghost) pcb_ghost();
}

module plate(n) {
    x0 = -(grid_cols * pitch_x - plate_gap) / 2 + plate_w / 2;
    y0 = -(grid_rows * pitch_y - plate_gap) / 2 + plate_w / 2;
    for (i = [0 : n - 1])
        translate([x0 + (i % grid_cols) * pitch_x, y0 + floor(i / grid_cols) * pitch_y, 0])
            one();
}

if (copies > 1) plate(copies); else one();
