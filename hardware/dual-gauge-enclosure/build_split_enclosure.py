"""Revision 8: separate face-down front and floor-down electronics tray.

Reuses the proven shell/display geometry. Run this file for revision 8;
build_enclosure.py and parameters.json retain the revision 7 one-piece design.
All coordinates and hardware dimensions are in millimeters.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Error
import build_enclosure as b
import matplotlib.pyplot as plt
from interior_mounts import make_interior, component_envelopes

ROOT = Path(__file__).resolve().parent
P = json.loads((ROOT / "parameters_v8.json").read_text())
# Only interior and joint parameters differ; the shared shell constants stay fixed.
assert all(P[k] == v for k, v in b.P.items() if k != "interior")
b.P = P
J = P["split_joint"]


def hex_prism(across_flats, height):
    return Manifold.cylinder(height, across_flats/math.sqrt(3), circular_segments=6)


def joint_front():
    front = b.make_face("m2")
    w = J["tab_width"]/2
    bottom, top = J["floor_pad_top_z"], J["tab_top_z"]
    pocket_bottom = top-J["nut_washer_depth"]
    for x in J["centers_x"]:
        # Tab underside seats flat on its floor pad. Its sloped root overlaps
        # the rear of the face; both solids grow from the bed in face-down printing.
        root0, root1 = b.K*bottom+b.T/b.C-.2, b.K*top+b.T/b.C-.2
        front += b.yz_prism([[root0,bottom],[J["tab_rear_y"],bottom],
                            [J["tab_rear_y"],top],[root1,top]],x-w,x+w)
        # Two narrow root ribs leave the nut accessible from above.
        for lo,hi in [(x-w,x-w+.8),(x+w-.8,x+w)]:
            front += b.yz_prism([[root1,top-.1],[7.5,top-.1],
                                [b.K*11.8+b.T/b.C-.2,11.8]],lo,hi)
        front -= b.cylinder(J["bolt_clearance_diameter"]/2,20).translate([x,J["bolt_y"],-1])
        front -= hex_prism(J["nut_pocket_across_flats"],20).translate([x,J["bolt_y"],pocket_bottom])
        # User's spring washers are smaller than the 4 mm nut; both drop
        # through the same open hex pocket, with a combined 2 mm stack allowance.
    return front


def joint_floor():
    floor = b.make_base()
    w, gap = J["tab_width"]/2,J["clearance"]
    pad_w = w+gap+1.2
    top = J["floor_pad_top_z"]
    for x in J["centers_x"]:
        floor += b.box(x-pad_w,x+pad_w,2,J["tab_rear_y"]+gap+1.2,b.T-.1,top)
        # U-shaped locating fences leave room for lowering the face onto the
        # floor, register the tabs, and keep shear loads off the bolt shanks.
        for lo,hi in [(x-pad_w,x-w-gap),(x+w+gap,x+pad_w)]:
            floor += b.box(lo,hi,7,J["tab_rear_y"]+gap+1.2,top-.1,top+1)
        floor += b.box(x-pad_w,x+pad_w,J["tab_rear_y"]+gap,
                       J["tab_rear_y"]+gap+1.2,top-.1,top+1)
        floor -= b.cylinder(J["bolt_clearance_diameter"]/2,20).translate([x,J["bolt_y"],-1])
        floor -= b.cylinder(J["head_recess_diameter"]/2,J["head_recess_depth"]+1).translate([x,J["bolt_y"],-1])
    # A matching inclined edge clears the face by 0.2 mm. The pad/tab bearing
    # planes establish the angle; this seam is not a press fit.
    floor -= b.yz_prism([[-10,-1],[b.K*(-1)+b.T/b.C+gap,-1],
                         [b.K*(b.H+1)+b.T/b.C+gap,b.H+1],[-10,b.H+1]],-b.HALF-1,b.HALF+1)
    return floor


def export(solid, name, rotation=None):
    assert solid.status() == Error.NoError and len(solid.decompose()) == 1, name
    if rotation:
        solid = solid.rotate(rotation)
    m = b.mesh(solid)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0, name
    assert abs(m.bounds[0,2]) < 1e-5, (name,m.bounds)
    m.apply_translation([-m.bounds[:,0].mean(),-m.bounds[:,1].mean(),0])
    m.export(ROOT/name)
    check = trimesh.load_mesh(ROOT/name)
    assert check.is_watertight and check.is_winding_consistent
    return {"watertight":True,"connected_solids":1,"volume_mm3":round(check.volume,2),
            "bounds_mm":check.bounds.tolist(),"print_rotation_deg":rotation or [0,0,0]}


def hardware(washer):
    parts = []
    pb = J["tab_top_z"]-J["nut_washer_depth"]
    for x in J["centers_x"]:
        shank = b.cylinder(1,J["bolt_length"]).translate([x,J["bolt_y"],J["head_recess_depth"]])
        head = b.cylinder(1.9,2).translate([x,J["bolt_y"],J["head_recess_depth"]-2])
        nut_z = pb+(J["washer_thickness_allowance"] if washer else 0)
        nut = (hex_prism(J["nut_across_flats"],J["nut_thickness"])-b.cylinder(1.01,3)).translate([x,J["bolt_y"],nut_z])
        parts.extend([shank+head,nut])
        if washer:
            parts.append((b.cylinder(J["washer_diameter_allowance"]/2,J["washer_thickness_allowance"])
                          -b.cylinder(1.1,2)).translate([x,J["bolt_y"],pb]))
    return parts


def validate(front, floor, cover):
    # Parts must mate without occupying the same volume.
    assert (front ^ floor).volume() < 1e-5
    assembled = front+floor
    lifts = [.1,.3,1,3,5,10,20,40,b.H]
    for dz in [0]+lifts:
        assert (assembled ^ cover.translate([0,0,dz])).volume() < 1e-5
        assert (floor ^ front.translate([0,0,dz])).volume() < 1e-5, "Front cannot seat vertically"
    interior = b.validate_interior(assembled,cover,lifts)
    for cx in [-P["screen_center_spacing"]/2,P["screen_center_spacing"]/2]:
        assert (assembled ^ b.display_envelope(cx)).volume() < 1e-5
    # Confirm every interior mount remains intact after splitting.
    mounts, _ = make_interior(P)
    for name,mount in mounts.items():
        if name != "gyro":
            assert (mount-floor).volume() < 1e-5, name
    # Hardware is separate metal, not printed. Both stack options must clear
    # the plastic, cover, components and front hardware allowance.
    for washer in [False,True]:
        hparts = hardware(washer)
        for h in hparts:
            assert (h ^ assembled).volume() < 1e-5, "Joint hardware hits plastic"
            assert (h ^ cover).volume() < 1e-5
            for env in component_envelopes(P).values():
                assert (h ^ env).volume() < 1e-5
        for n,a in enumerate(hparts):
            for c in hparts[n+1:]:
                assert (a ^ c).volume() < 1e-5
    # Nut and washer loading paths must remain accessible before fitting boards.
    pb = J["tab_top_z"]-J["nut_washer_depth"]
    for x in J["centers_x"]:
        nut = hex_prism(J["nut_across_flats"],1.5).translate([x,J["bolt_y"],pb+.5])
        washer = b.cylinder(J["washer_diameter_allowance"]/2,.5).translate([x,J["bolt_y"],pb])
        for dz in [0,.5,1,2,4,8]:
            assert (nut.translate([0,0,dz]) ^ front).volume() < 1e-5
        for dz in [0,.5,1,2,4,8]:
            assert (washer.translate([0,0,dz]) ^ front).volume() < 1e-5
        # Real bearing annuli remain underneath the head and nut pockets.
        for z in [J["head_recess_depth"]+.01,pb-.21]:
            annulus=(b.cylinder(1.8,.2)-b.cylinder(1.12,.2)).translate([x,J["bolt_y"],z])
            assert (annulus-assembled).volume() < 1e-5
    assert abs(P["interior"]["can"]["x"]+P["interior"]["can"]["size_x"]/2-P["interior"]["cable_saddle"]["x"]) < 1e-6
    # Same complete planar front on the bed; no tab or rib protrudes past it.
    f=b.mesh(front.rotate([P["face_tilt_deg"]+90,0,0]))
    def area(m):
        return float(m.area_faces[np.all(np.abs(m.triangles[:,:,2]) < 1e-5,axis=1)].sum())
    face_area=area(b.mesh(b.make_face("m2").rotate([P["face_tilt_deg"]+90,0,0])))
    assert abs(f.bounds[0,2]) < 1e-5 and abs(area(f)-face_area) < .05
    return {"revision":8,"units":"mm","interior":interior,"joint":J,
            "front_floor_overlap_mm3":(front ^ floor).volume(),
            "front_bed_contact_area_mm2":round(area(f),2),
            "cover_lift_positions_checked_mm":lifts,
            "front_vertical_assembly_checked":True,"nut_and_washer_loading_checked":True,
            "hardware_clearances_with_and_without_washers":True,
            "can_and_saddle_centered":True,
            "limitations":"Geometric checks only; not sliced or physically tested. Spring washer OD is bounded by the user's 4 mm nut; 0.5 mm compressed washer thickness is an allowance."}


def render(front, floor, cover):
    front_im=b.render_solids([(front.rotate([95,0,0]),"#adc2d3",[0,0,0])],"front_v8_print_preview.png")
    floor_im=b.render_solids([(floor.rotate([0,0,180]),"#c4d3bf",[0,0,0])],"floor_v8_print_preview.png")
    exploded=b.render_solids([(front.rotate([0,0,180]),"#adc2d3",[0,16,0]),
                             (floor.rotate([0,0,180]),"#c4d3bf",[0,0,0])],"split_v8_exploded.png")
    # Crop around the middle tab to make the recess and nut pocket visible.
    crop=b.box(-7,7,0,16,0,13)
    detail=b.render_solids([((front ^ crop).rotate([0,0,180]),"#adc2d3",[0,0,2]),
                           ((floor ^ crop).rotate([0,0,180]),"#c4d3bf",[0,0,0])],"joint_v8_detail.png")
    fig,axes=plt.subplots(2,2,figsize=(14,10),facecolor="#f3f5f7")
    for ax,im,title in zip(axes.flat,[front_im,floor_im,exploded,detail],
                          ["FRONT: DISPLAY FACE ON THE BED","FLOOR: MOUNTS UP",
                           "TWO SEPARATE PRINTS, ONE BOLTED CHASSIS","CENTRAL JOINT: SEPARATED TO SHOW THE SEATS"]):
        ax.imshow(im);ax.axis("off");ax.set_title(title,loc="left",fontsize=10)
    fig.suptitle("REVISION 8 · SPLIT FRONT AND FLOOR",x=.06,ha="left",fontsize=21,color="#182d3f")
    fig.text(.06,.025,"Three M2×6 bolts · 4 mm nuts · 2 mm nut/washer allowance · Raised, centered CAN cradle · Existing cover fits",fontsize=10)
    fig.tight_layout(rect=[.03,.05,.97,.94])
    fig.savefig(ROOT/"split_v8_preview.png",dpi=150,facecolor=fig.get_facecolor());plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--floor-only",action="store_true",help="Export only the separate floor for fast mount iterations")
    args=parser.parse_args()
    front,floor=joint_front(),joint_floor()
    _,cover=b.make_parts("m2")
    report=validate(front,floor,cover)
    report["parts"]={"floor_v8_print.stl":export(floor,"floor_v8_print.stl")}
    if not args.floor_only:
        report["parts"]["front_v8_print.stl"]=export(front,"front_v8_print.stl",[95,0,0])
        # A small pair lets the new nut pocket and locating fit be checked
        # without spending a full front/floor print on the first joint trial.
        crop=b.box(-7,7,0,16,0,13)
        report["optional_joint_coupons"]={
            "joint_front_v8_test.stl":export(front ^ crop,"joint_front_v8_test.stl",[95,0,0]),
            "joint_floor_v8_test.stl":export(floor ^ crop,"joint_floor_v8_test.stl")}
        # Coordinate-reference files are kept visibly distinct from print files.
        b.mesh(front).export(ROOT/"front_v8_assembly.stl")
        b.mesh(floor).export(ROOT/"floor_v8_assembly.stl")
        cp=cover.rotate([180,0,0]).translate([0,b.D,b.H])
        report["parts"]["cover_v8_print.stl"]=export(cp,"cover_v8_print.stl")
        render(front,floor,cover)
    (ROOT/("floor_v8_validation.json" if args.floor_only else "validation_v8_split.json")).write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
