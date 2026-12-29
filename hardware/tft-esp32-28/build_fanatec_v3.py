"""Lower the flush v2 arms by another 5 mm for a curved wheelbase."""
import json
import numpy as np

import build_fanatec_v2 as short
from build_fanatec_v2 import old, ROOT, export

EXTRA = 5.
DROP = short.DROP + EXTRA
HIGH, LOW = short.HIGH + EXTRA, short.LOW + EXTRA
LOCAL_TOP = short.TOP_ABOVE_AXIS - EXTRA
NAME = 'fanatec_arm_short_v3'


def arm(x):
    return short.arm(x, DROP)


def validate():
    short.validate(DROP, LOCAL_TOP)
    # Bound the crown separately from the two lower shelf contact areas.
    # These are clearance assumptions, not a scan of the fins or shaft.
    crown = old.box(old.AXES[0]+old.WIDTH/2, old.AXES[1]-old.WIDTH/2,
                    HIGH-160, HIGH+short.TOP_ABOVE_AXIS, -160, short.PLANE)
    old.v2.clear(crown, old.base()+old.v3.front())
    x = old.AXES[0]
    solid = arm(x)
    previous = short.arm(x)
    # Compare both the unmodified bend and the translated slotted end.
    for y0, y1, shift in [(short.UNDER-short.GUSSET, 60, 0),
                          (LOW-10, short.UNDER-short.GUSSET, EXTRA)]:
        region = old.box(x-10, x+10, y0, y1, -30, 30)
        expected = previous.translate([0, shift, 0]) ^ region
        actual = solid ^ region
        assert (expected-actual).volume() + (actual-expected).volume() < 1e-6


def main():
    validate()
    solid = arm(old.AXES[0])
    previous = short.arm(old.AXES[0])
    export(solid, NAME+'_assembly')
    side = solid.rotate([0, -90, 0])
    mesh = export(side.translate((-np.array(side.bounding_box()[:3])).tolist()), NAME+'_print')
    assert np.allclose(mesh.bounds[0], 0)
    assert np.isclose(mesh.extents[1], previous.bounding_box()[4]-previous.bounding_box()[1]-EXTRA)
    report = dict(print_size_mm=mesh.extents.round(4).tolist(), pitch_mm=old.PITCH,
                  slot_width_mm=old.SLOT, travel_mm=HIGH-LOW,
                  shorter_than_v2_mm=EXTRA, shorter_than_v1_mm=DROP,
                  case_bottom_above_axis_mm=[old.BOTTOM-HIGH, old.BOTTOM-LOW],
                  tip_below_axis_mm=[LOW-solid.bounding_box()[1], HIGH-solid.bounding_box()[1]],
                  bezel_to_leg_front_mm=0, v2_bend_and_slot_preserved=True,
                  assumed_top_under_arms_mm=LOCAL_TOP, assumed_crown_mm=short.TOP_ABOVE_AXIS,
                  assumed_bevel_legs_mm=[short.GUSSET]*2,
                  minimum_crown_gap_mm=old.BOTTOM-HIGH-short.TOP_ABOVE_AXIS,
                  minimum_shelf_gap_mm=short.UNDER-HIGH-LOCAL_TOP,
                  physical_fit_verified=False)
    (ROOT/'validation_fanatec_v3.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    main()
