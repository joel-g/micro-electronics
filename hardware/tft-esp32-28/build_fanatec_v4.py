"""Keep v3's lowest display setting and gain 5 mm of shaft-side clearance."""
import json
import numpy as np

import build_fanatec_v3 as v3
from build_fanatec_v3 import old, short, ROOT, export

TRIM = 5.
HIGH, LOW = v3.HIGH, v3.LOW + TRIM
NAME = 'fanatec_arm_short_v4'


def arm(x):
    # Remove a band from the straight slot walls. Translate the entire end
    # cap, including its radius and the original amount of material below it.
    source = v3.arm(x)
    split = (HIGH + LOW)/2
    upper = source ^ old.box(x-10, x+10, split, 60, -30, 30)
    end = source.translate([0, TRIM, 0]) ^ old.box(x-10, x+10, LOW-10, split, -30, 30)
    return (upper + end).simplify(.0001)


def main():
    v3.validate()
    x = old.AXES[0]
    solid = arm(x)
    previous = v3.arm(x)
    tip = solid.bounding_box()[1]
    assert np.isclose(tip, previous.bounding_box()[1]+TRIM)
    assert np.isclose(LOW-tip, 9)
    # No extra material outside the lower slot. The remaining travel is
    # contained in v3's checked range, with the upper stop unchanged.
    added = solid - previous
    old.v2.clear(added, old.box(x-10, x+10, LOW, 60, -30, 30))
    old.v2.clear(added, old.base()+old.v3.front())
    for z, diameter, length in [(short.PLANE-1, old.SLOT, old.LEG+2), (old.PLANE, 14, 45)]:
        sweep = short.Manifold.batch_hull([old.cyl(x, y, z, diameter, length) for y in (LOW,HIGH)])
        old.v2.clear(sweep, solid)
    cap = old.box(x-10, x+10, tip, LOW, -30, 30)
    expected = previous.translate([0,TRIM,0]) ^ cap
    actual = solid ^ cap
    assert (expected-actual).volume() + (actual-expected).volume() < 1e-6
    export(solid, NAME+'_assembly')
    side = solid.rotate([0,-90,0])
    mesh = export(side.translate((-np.array(side.bounding_box()[:3])).tolist()), NAME+'_print')
    assert np.allclose(mesh.bounds[0], 0)
    report = dict(print_size_mm=mesh.extents.round(4).tolist(), pitch_mm=old.PITCH,
                  slot_width_mm=old.SLOT, travel_mm=HIGH-LOW,
                  shorter_than_v3_mm=TRIM, shorter_than_v2_mm=v3.EXTRA+TRIM,
                  case_bottom_above_axis_mm=[old.BOTTOM-HIGH, old.BOTTOM-LOW],
                  tip_below_axis_mm=[LOW-tip, HIGH-tip], end_wall_mm=LOW-tip-old.SLOT/2,
                  bezel_to_leg_front_mm=0, physical_fit_verified=False,
                  shaft_clearance_verified=False)
    (ROOT/'validation_fanatec_v4.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    main()
