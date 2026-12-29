"""Short, flush Fanatec arm. Keep the v3 front and v4 base fixed in assembly."""
import json
import numpy as np
from manifold3d import Manifold

import build_fanatec_v1 as old
from build_face_fit_v1 import ROOT, export

DROP = 20.
PLANE = old.PLANE - old.LEG
HIGH = old.HIGH_END + DROP
LOW = old.LOW_END + DROP
UNDER = old.BOTTOM - 1 - old.LEG
# Infer the top from the reported clearance to the flat underside of the v1 L.
TOP_ABOVE_AXIS = UNDER - old.HIGH_END - 20.
GUSSET = 4.
NAME = 'fanatec_arm_short_v2'


def arm(x, drop=DROP):
    original = old.arm(x)
    # Preserve the rear plate. Shorten the shelf so the leg front meets the bezel
    # plane. Rebuild the v1 gusset at the new bend below.
    upper = original ^ old.box(x-10, x+10, UNDER, 60, old.BACK-old.PLATE, old.PLANE)
    # Move the complete slotted foot including its bottom end. Clip at the shelf.
    moved = original.translate([0, drop, -old.LEG])
    foot = moved ^ old.box(x-10, x+10, old.LOW_END+drop-10, UNDER-GUSSET, PLANE, old.PLANE)
    gusset = Manifold.batch_hull([
        old.box(x-old.WIDTH/2, x+old.WIDTH/2, UNDER-GUSSET, UNDER+1, PLANE, old.PLANE),
        old.box(x-old.WIDTH/2, x+old.WIDTH/2, UNDER, UNDER+1, PLANE-GUSSET, old.PLANE)])
    return (upper + foot + gusset).simplify(.0001)


def validate(drop=DROP, local_top=TOP_ABOVE_AXIS):
    high, low = old.HIGH_END + drop, old.LOW_END + drop
    tray, face = old.base(), old.v3.front()
    arms = arm(old.AXES[0], drop) + arm(old.AXES[1], drop)
    clear = old.v2.clear
    clear(arms, tray+face)
    clear(arms, old.v3.port(old.v3.USB_WIDTH, old.v3.USB_BOTTOM, old.v3.USB_TOP))
    # Lowest screen position bounds the flat wheelbase envelope at all heights.
    wheel = old.box(-50, 140, high-160, high+local_top, -160, PLANE)
    # Reported bevel is unmeasured. Model the minimum 45-degree relief
    # for the retained triangular brace at the absolute bottom setting.
    top = high + local_top
    relief = Manifold.batch_hull([
        old.box(-51,141,top-GUSSET,top+1,PLANE,PLANE+1),
        old.box(-51,141,top,top+1,PLANE-GUSSET,PLANE+1)])
    assert np.isclose((wheel ^ arms).volume(), old.WIDTH * GUSSET**2)
    wheel -= relief
    clear(wheel, arms+tray+face)
    assert np.isclose(arms.bounding_box()[5], face.bounding_box()[5])
    assert np.isclose(arms.bounding_box()[1], old.arm(old.AXES[0]).bounding_box()[1]+drop)
    for x in old.AXES:
        # Check the complete portion below the bend in wheelbase coordinates.
        region = old.box(x-10, x+10, low-10, UNDER-GUSSET, PLANE-1, old.PLANE+1)
        expected = old.arm(x).translate([0, drop, -old.LEG]) ^ region
        actual = arms ^ region
        assert (expected-actual).volume() + (actual-expected).volume() < 1e-6
        for y in old.ROWS:
            bolt = old.cyl(x, y, old.BACK-old.PLATE, 3, 10)
            head = old.cyl(x, y, old.BACK-old.PLATE-3, 5.7, 3)
            clear(head+bolt, arms+tray+wheel)
        for z, diameter, length in [(PLANE-1, 6, old.LEG+2), (old.PLANE, 14, 45)]:
            sweep = Manifold.batch_hull([old.cyl(x, y, z, diameter, length) for y in (low, high)])
            clear(sweep, arms+tray+face)


def main():
    validate()
    solid = arm(old.AXES[0])
    export(solid, NAME+'_assembly')
    side = solid.rotate([0, -90, 0])
    mesh = export(side.translate((-np.array(side.bounding_box()[:3])).tolist()), NAME+'_print')
    assert np.allclose(mesh.bounds[0], 0)
    report = dict(print_size_mm=mesh.extents.round(4).tolist(), pitch_mm=old.PITCH,
                  slot_width_mm=old.SLOT, travel_mm=HIGH-LOW, shorter_by_mm=DROP,
                  case_bottom_above_axis_mm=[old.BOTTOM-HIGH, old.BOTTOM-LOW],
                  tip_below_axis_mm=[9, HIGH-LOW+9], foot_matches_v1_at_equal_slot_position=True,
                  bezel_forward_of_mount_mm=old.PLANE-PLANE, bezel_to_leg_front_mm=0,
                  inferred_top_above_axis_mm=TOP_ABOVE_AXIS,
                  assumed_bevel_legs_mm=[GUSSET,GUSSET],
                  nominal_shelf_clearance_mm=[UNDER-HIGH-TOP_ABOVE_AXIS, UNDER-LOW-TOP_ABOVE_AXIS],
                  physical_fit_verified=False)
    (ROOT/'validation_fanatec_v2.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    main()
