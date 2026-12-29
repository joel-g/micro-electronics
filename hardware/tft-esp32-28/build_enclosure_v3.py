"""V3 fit revision, retaining the printed v2 fastening geometry and frame."""
import json

import numpy as np
from manifold3d import CrossSection, Manifold

import module_v1 as hw
import build_enclosure_v2 as v2
from build_face_fit_v1 import ROOT, export

LEFT, RIGHT = v2.MASK_X - 1, v2.MASK_X + 4
UPPER, LOWER = v2.MASK_Y, v2.MASK_Y
WINDOW = (hw.GLASS_W - LEFT - RIGHT, hw.GLASS_H - UPPER - LOWER)
USB_WIDTH = v2.USB_WIDTH - 2 * 3.5
USB_BOTTOM = v2.USB_BOTTOM + 1.5
USB_TOP = v2.LIP - 3
TAB_GAP = .25
EDGE_GAP = .25
BORDER = v2.WALL + EDGE_GAP
WALL_X = hw.PCB_W + EDGE_GAP
CAVITY = (hw.PCB_W + 2*EDGE_GAP, hw.PCB_H + 2*EDGE_GAP)
OUTLINE = CrossSection.square([hw.PCB_W, hw.PCB_H]).offset(BORDER, circular_segments=64)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def window(left, right, upper, lower):
    return box(hw.GLASS_X + left, hw.GLASS_X + hw.GLASS_W - right,
               hw.GLASS_Y + upper, hw.GLASS_Y + hw.GLASS_H - lower,
               v2.LIP, v2.TOP)


def port(width, bottom, top):
    return box(WALL_X, WALL_X + v2.WALL, hw.USB_Y - width/2,
               hw.USB_Y + width/2, bottom, top)


def front():
    # Recut the entire aperture, leaving the original posts and screw seats.
    blank = v2.front() + window(v2.MASK_X, v2.MASK_X, v2.MASK_Y, v2.MASK_Y)
    blank = blank ^ OUTLINE.extrude(v2.TOP + 1)
    tab = port(USB_WIDTH - 2*TAB_GAP, USB_TOP, v2.LIP)
    return ((blank - window(LEFT, RIGHT, UPPER, LOWER)) + tab).simplify(.0001)


def base():
    # Keep the printed floor and bosses inside the new cavity. Replace all
    # four walls, with square internal corners for the unknown PCB radii.
    cavity = box(-EDGE_GAP, WALL_X, -EDGE_GAP, hw.PCB_H+EDGE_GAP, v2.BACK, v2.RIM+1)
    shell = OUTLINE.extrude(v2.RIM-v2.BACK).translate([0, 0, v2.BACK])
    part = (shell - cavity) + (v2.base() ^ cavity)
    return (part - port(USB_WIDTH, USB_BOTTOM, v2.RIM)).simplify(.0001)


def validate(face, tray):
    pcb, glass, rear = hw.module()
    old_face, old_base = v2.front(), v2.base()
    v2.clear(face, tray)
    for part in (face, tray):
        for obstacle in (pcb, hw.glass_box(EDGE_GAP, hw.RISE + v2.GAP),
                         port(USB_WIDTH, USB_BOTTOM, USB_TOP),
                         window(LEFT, RIGHT, UPPER, LOWER)):
            v2.clear(part, obstacle)
    # Test all four diagonal limits of PCB translation and screw clearance.
    for dx in (-EDGE_GAP, EDGE_GAP):
        for dy in (-EDGE_GAP, EDGE_GAP):
            shifted = (pcb + glass).translate([dx, dy, 0])
            v2.clear(shifted, face + tray)
            for x, y in hw.HOLES:
                v2.clear(shifted, hw.cylinder(x, y, -1, 3, v2.TOP))
    for axis in (0, 1):
        for sign in (-1, 1):
            shift = [0., 0., 0.]
            shift[axis] = sign * (EDGE_GAP + .01)
            assert (pcb.translate(shift) ^ tray).volume() > 0
    for x, y in hw.HOLES:
        rear -= hw.cylinder(x, y, v2.BACK, v2.BOSS, -v2.BACK + 1)
        screw = hw.cylinder(x, y, v2.SEAT-v2.SCREW, 3, v2.SCREW)
        screw += hw.cylinder(x, y, v2.SEAT, 5.7, 3)
        v2.clear(screw, face + tray)
        zone = hw.cylinder(x, y, v2.BACK, v2.BOSS, v2.TOP-v2.BACK)
        for old, new in ((old_face, face), (old_base, tray)):
            v2.clear(zone, (old - new) + (new - old))
    v2.clear(tray, rear)


def main():
    face, tray = front(), base()
    validate(face, tray)
    report = {
        'window_mm': WINDOW, 'glass_overlap_mm': dict(left=LEFT, right=RIGHT, top=UPPER, bottom=LOWER),
        'window_center_shift_x_from_v2_mm': (LEFT-RIGHT)/2,
        'glass_gap_mm': v2.GAP, 'pcb_edge_clearance_mm': EDGE_GAP,
        'cavity_mm': CAVITY, 'pcb_translation_limits_checked': True,
        'usb_clear_width_depth_mm': [USB_WIDTH, round(USB_TOP-USB_BOTTOM, 3)],
        'usb_z_mm': [USB_BOTTOM, round(USB_TOP, 3)], 'tab_side_gap_mm': TAB_GAP,
        'v2_fastener_geometry_retained': True, 'single_solid_watertight_exports': True,
        'physical_fit_verified': True,
        'fit_scope': 'User confirmed printed v3 enclosure fit with their USB-C cable plugged in.',
    }
    for name, part in [('front', face), ('base', tray)]:
        export(part, f'{name}_v3_assembly')
        oriented = part if name == 'front' else part.translate([BORDER, BORDER, -v2.BACK])
        mesh = export(oriented, f'{name}_v3_print', name == 'front')
        assert np.allclose(mesh.bounds[0], 0)
        report[name + '_size_mm'] = mesh.extents.round(4).tolist()
    (ROOT / 'validation_v3.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report)


if __name__ == '__main__':
    main()
