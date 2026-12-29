"""Integrated TFT enclosure. All Z values referenced to the rear PCB surface."""
import json

import numpy as np
from manifold3d import CrossSection, Manifold

import module_v1 as hw
from build_face_fit_v1 import BORDER, BORE_D, POST_D, ROOT, export

INSERT = json.loads((ROOT.parent / 'crv-clock-insert/parameters_amps_heatset_v4.json').read_text())
PILOT = INSERT['insert_pilot_diameter']
DEPTH = INSERT['insert_pocket_depth']
BOSS = INSERT['insert_boss_diameter']
LEAD = INSERT['insert_lead_depth']
MOUTH = INSERT['insert_lead_diameter']

MASK_X, MASK_Y = 2.5, 1.5
WINDOW = (hw.GLASS_W - 2 * MASK_X, hw.GLASS_H - 2 * MASK_Y)
GAP = 0.4
LIP = hw.PCB_T + hw.RISE + GAP
SCREW = 12
SEAT = 7.5
RECESS_D, RECESS_H = 6.0, 3.2
TOP = SEAT + RECESS_H
BACK, FLOOR, WALL = -8.5, 2.0, 2.0
RIM = LIP - 0.1  # Avoid bottoming the shell before the posts seat.
USB_WIDTH, USB_BOTTOM = 18, -6  # Provisional open notch for plug body.
OUTLINE = CrossSection.square([hw.PCB_W, hw.PCB_H], center=True).offset(
    BORDER, circular_segments=64).translate([hw.PCB_W / 2, hw.PCB_H / 2])


def front():
    part = OUTLINE.extrude(TOP - LIP).translate([0, 0, LIP])
    part -= Manifold.cube([*WINDOW, TOP]).translate(
        [hw.GLASS_X + MASK_X, hw.GLASS_Y + MASK_Y, LIP - 1])
    for x, y in hw.HOLES:
        part += hw.cylinder(x, y, hw.PCB_T, POST_D, LIP - hw.PCB_T + .01)
        part -= hw.cylinder(x, y, 0, BORE_D, TOP + 1)
        part -= hw.cylinder(x, y, SEAT, RECESS_D, RECESS_H + 1)
    return part.simplify(.0001)


def usb_cut():
    return hw.usb_plug_path(center_z=(RIM + USB_BOTTOM)/2, width=USB_WIDTH,
                            height=RIM - USB_BOTTOM, inset=1, reach=BORDER + 1, gap=0)


def base():
    part = OUTLINE.extrude(RIM - BACK).translate([0, 0, BACK])
    part -= OUTLINE.offset(-WALL).extrude(RIM - BACK).translate([0, 0, BACK + FLOOR])
    part -= usb_cut()
    for x, y in hw.HOLES:
        part += hw.cylinder(x, y, BACK, BOSS, -BACK)
        part -= hw.cylinder(x, y, -DEPTH, PILOT, DEPTH + .01)
        part -= Manifold.cylinder(LEAD, PILOT / 2, MOUTH / 2,
                                  circular_segments=96).translate([x, y, -LEAD])
    return part.simplify(.0001)


def clear(a, b):
    assert abs((a ^ b).volume()) < 1e-6


def main():
    face, tray = front(), base()
    pcb, glass, rear = hw.module()
    clear(face, tray)
    for part in (face, tray):
        for obstacle in (pcb, glass, hw.glass_box(GAP, hw.RISE + GAP), usb_cut()):
            clear(part, obstacle)
    penetration = SCREW - SEAT
    assert INSERT['insert_length'] <= penetration < DEPTH
    assert -BACK - DEPTH >= 1.8
    for x, y in hw.HOLES:
        # Only the four support footprints may enter the rear component envelope.
        rear -= hw.cylinder(x, y, BACK, BOSS, -BACK + 1)
        shaft = hw.cylinder(x, y, -penetration, 3, SCREW)
        head = hw.cylinder(x, y, SEAT, 5.7, 3)
        clear(shaft + head, face + pcb + tray)
        clear(hw.cylinder(x, y, -DEPTH, PILOT, DEPTH + 1), tray)
        floor = hw.cylinder(x, y, BACK, PILOT, -BACK - DEPTH)
        assert abs((floor - tray).volume()) < 1e-6
        # Check bearing surfaces under the head and on both sides of the PCB.
        for solid, z, outer, inner in [(face, SEAT - .2, 5.7, BORE_D),
                                       (face, hw.PCB_T, POST_D, hw.HOLE_D),
                                       (tray, -.2, BOSS, MOUTH)]:
            ring = hw.cylinder(x, y, z, outer, .2) - hw.cylinder(x, y, z, inner, .2)
            assert abs((ring - solid).volume()) < 1e-6
    clear(tray, rear)
    report = {
        'window_mm': WINDOW, 'mask_xy_mm': [MASK_X, MASK_Y], 'glass_gap_mm': GAP,
        'head_recess_diameter_depth_mm': [RECESS_D, RECESS_H],
        'pilot_diameter_depth_mm': [PILOT, DEPTH], 'entry_diameter_depth_mm': [MOUTH, LEAD],
        'screw_length_mm': SCREW, 'penetration_mm': penetration,
        'tip_clearance_mm': round(DEPTH - penetration, 3),
        'rear_keepout_exceptions_mm': {'diameter': BOSS, 'centers': hw.HOLES},
        'usb_notch_width_z_min_z_max_mm': [USB_WIDTH, USB_BOTTOM, RIM],
        'all_exports_watertight_positive_volume': True,
        'physical_fit_verified': True,
        'fit_scope': 'User confirmed overall v2 fit. Active area offsets and smaller USB-C opening pending measurement.',
    }
    for name, part in [('front', face), ('base', tray)]:
        export(part, f'{name}_v2_assembly')
        # The base prints rear-down. Preserve handedness and shift onto the bed.
        oriented = part if name == 'front' else part.translate([BORDER, BORDER, -BACK])
        mesh = export(oriented, f'{name}_v2_print', name == 'front')
        assert np.allclose(mesh.bounds[0], 0)
        report[name + '_size_mm'] = mesh.extents.round(4).tolist()
    (ROOT / 'validation_v2.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report)


if __name__ == '__main__':
    main()
