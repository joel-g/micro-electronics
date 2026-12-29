"""Base v4 and two identical upright arms. Module frame, +Y physically up."""
import json

import numpy as np
from manifold3d import Manifold

import module_v1 as hw
import build_enclosure_v2 as v2
import build_enclosure_v3 as v3
from build_face_fit_v1 import ROOT, export

PITCH, SLOT, TRAVEL = 56., 6.6, 20.
LEG, WIDTH, PLATE = 6., 16., 5.5
LOW = 58.  # From M6 axis to case bottom at lowest setting.
BOTTOM = -v3.BORDER
PLANE = v2.TOP  # Front of display flush with accessory mounting surface.
BACK = v2.BACK - (v2.INSERT['insert_boss_depth'] - v2.FLOOR)
AXES = [(hw.PCB_W + s*PITCH)/2 for s in (-1, 1)]
ROWS = [hw.PCB_H/2 + s*15 for s in (-1, 1)]
HIGH_END = BOTTOM - LOW
LOW_END = HIGH_END - TRAVEL
box = v3.box
cyl = hw.cylinder


def base():
    part = v3.base() + v3.OUTLINE.extrude(v2.BACK-BACK).translate([0, 0, BACK])
    for x in AXES:
        for y in ROWS:
            part -= cyl(x, y, BACK-.1, v2.PILOT, v2.DEPTH+.1)
            part -= Manifold.cylinder(v2.LEAD, v2.MOUTH/2, v2.PILOT/2,
                                      circular_segments=96).translate([x, y, BACK])
    return part.simplify(.0001)


def arm(x):
    def strip(y0, y1, z0, z1):
        return box(x-WIDTH/2, x+WIDTH/2, y0, y1, z0, z1)

    shelf = BOTTOM - 1
    rear = BACK - PLATE
    part = strip(LOW_END-9, shelf, PLANE, PLANE+LEG)
    part += strip(shelf-LEG, shelf, rear, PLANE+LEG)
    part += strip(shelf-LEG, ROWS[-1]+8, rear, BACK)
    # Inside gusset under the shelf, clear of the wheelbase even at minimum height.
    part += Manifold.batch_hull([strip(shelf-LEG-4, shelf, PLANE, PLANE+LEG),
                                 strip(shelf-LEG, shelf, PLANE-4, PLANE+LEG)])
    slot = Manifold.batch_hull([cyl(x, y, PLANE-1, SLOT, LEG+2)
                                for y in (LOW_END, HIGH_END)])
    part -= slot
    for y in ROWS:
        part -= cyl(x, y, rear-1, v2.BORE_D, PLATE+2)
    return part.simplify(.0001)


def mount_fit():
    # Round holes give a quick pitch test. Raised link clears the logo area.
    a, b = AXES
    part = box(a-8, b+8, HIGH_END+9, HIGH_END+15, PLANE, PLANE+LEG)
    for x in AXES:
        part += box(x-8, x+8, HIGH_END-9, HIGH_END+12, PLANE, PLANE+LEG)
        part -= cyl(x, HIGH_END, PLANE-1, SLOT, LEG+2)
    return part.simplify(.0001)


def validate(tray, arms, gauge):
    face = v3.front()
    v3.validate(face, tray)
    # Pilots extend 0.2 mm into the old floor. The cavity must stay identical.
    old = v3.base()
    v2.clear(old-tray, box(-10, 100, -10, 60, BACK+v2.DEPTH, PLANE))
    v2.clear(tray-old, box(-10, 100, -10, 60, v2.BACK, PLANE))
    v2.clear(arms, tray+face)
    v2.clear(arms, v3.port(v3.USB_WIDTH, v3.USB_BOTTOM, v3.USB_TOP))
    # Conservative flat wheelbase top 30 mm above upper holes. Lowest pose
    # bounds the full height sweep. Local contours need a physical check.
    wheel = box(-50, 140, HIGH_END-160, HIGH_END+30, -160, PLANE)
    v2.clear(wheel, tray+face+arms)
    reach = 10 - PLATE
    assert v2.INSERT['insert_length'] <= reach < v2.DEPTH
    for x in AXES:
        for y in ROWS:
            floor = cyl(x, y, BACK+v2.DEPTH, v2.PILOT, 1.8)
            assert abs((floor-tray).volume()) < 1e-6
            v2.clear(cyl(x, y, BACK-.1, v2.PILOT, v2.DEPTH+.1), tray)
            bolt = cyl(x, y, BACK-PLATE, 3, 10)
            head = cyl(x, y, BACK-PLATE-3, 5.7, 3)
            v2.clear(head+bolt, tray+arms+wheel)
        # Swept shaft, washer and front tool access along the entire slot.
        for z, diameter, length in [(PLANE-1, 6, LEG+2), (PLANE+LEG, 14, 45)]:
            sweep = Manifold.batch_hull([cyl(x, y, z, diameter, length)
                                         for y in (LOW_END, HIGH_END)])
            v2.clear(sweep, tray+face+arms)
        v2.clear(cyl(x, HIGH_END, PLANE-1, 6, LEG+2), gauge)


def main():
    tray, gauge = base(), mount_fit()
    left, right = map(arm, AXES)
    validate(tray, left+right, gauge)
    report = dict(rear_insert_centers_mm=[[x,y] for x in AXES for y in ROWS],
                  rear_pilot_diameter_depth_mm=[v2.PILOT, v2.DEPTH],
                  m3_penetration_mm=10-PLATE, rear_floor_mm=1.8,
                  mount_pitch_mm=PITCH, slot_width_mm=SLOT, travel_mm=TRAVEL,
                  case_bottom_above_bolts_mm=[LOW, LOW+TRAVEL],
                  display_forward_offset_mm=0, assumed_top_above_bolts_mm=30,
                  reference_holder_pitch_mm=55.87, v3_interior_retained=True,
                  fit_gauge_verified=True,
                  fit_scope='User confirmed the gauge and mounted v1 at minimum height. Full travel unverified.',
                  reported_low_setting_gap_mm=20,
                  physical_fit_verified=False, print_dimensions_mm={})
    for name, solid in [('base_v4', tray), ('fanatec_arm_v1', left),
                        ('fanatec_fit_v1', gauge)]:
        export(solid, name+'_assembly')
        oriented = solid.rotate([0, -90, 0]) if name == 'fanatec_arm_v1' else solid
        offset = -np.array(oriented.bounding_box()[:3])
        mesh = export(oriented.translate(offset.tolist()), name+'_print')
        assert np.allclose(mesh.bounds[0], 0)
        report['print_dimensions_mm'][name] = mesh.extents.round(4).tolist()
    (ROOT/'validation_fanatec_v1.json').write_text(json.dumps(report, indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    main()
