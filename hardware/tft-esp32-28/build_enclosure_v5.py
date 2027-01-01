"""Fit revision for the Fanatec enclosure. Keep the v1 module measurements intact."""
import json
import numpy as np
from manifold3d import Manifold

import module_v1 as hw
import build_enclosure_v2 as v2
import build_enclosure_v3 as v3
import build_fanatec_v1 as mount
from build_face_fit_v1 import ROOT, export

SKIN = round((v2.TOP - v2.LIP) * .85, 2)
TOP = v2.LIP + SKIN
RECESS = TOP - v2.SEAT


def front(centers):
    part = v3.OUTLINE.extrude(SKIN).translate([0, 0, v2.LIP])
    part -= v3.window(v3.LEFT, v3.RIGHT, v3.UPPER, v3.LOWER)
    part += v3.port(v3.USB_WIDTH - 2*v3.TAB_GAP, v3.USB_TOP, v2.LIP)
    for x, y in centers:
        part += hw.cylinder(x, y, hw.PCB_T, v2.POST_D, v2.LIP-hw.PCB_T+.01)
        part -= hw.cylinder(x, y, 0, v2.BORE_D, TOP+1)
        part -= hw.cylinder(x, y, v2.SEAT, v2.RECESS_D, RECESS+1)
    return part.simplify(.0001)


PITCH = (hw.PITCH_X + 1, hw.PITCH_Y + 1)
CENTERS = [((hw.PCB_W + sx*PITCH[0])/2, (hw.PCB_H + sy*PITCH[1])/2)
           for sy in (-1, 1) for sx in (-1, 1)]


def base():
    # Clear just the interior above the floor. Rear mounting pilots stay intact.
    floor = v2.BACK + v2.FLOOR
    tray = mount.base() - v3.box(0, hw.PCB_W, 0, hw.PCB_H, floor, .1)
    for x, y in CENTERS:
        tray += hw.cylinder(x, y, floor, v2.BOSS, -floor)
        tray -= hw.cylinder(x, y, -v2.DEPTH, v2.PILOT, v2.DEPTH+.01)
        tray -= Manifold.cylinder(v2.LEAD, v2.PILOT/2, v2.MOUTH/2,
                                  circular_segments=96).translate([x, y, -v2.LEAD])
    return tray.simplify(.0001)


def gauge():
    # Flat pattern check for the PCB holes before fitting brass inserts.
    strip = v3.box(0, hw.PCB_W, 0, hw.PCB_H, 0, 1.6)
    strip -= v3.box(hw.GLASS_X-.4, hw.GLASS_X+hw.GLASS_W+.4, 6, hw.PCB_H-6, -1, 2)
    for x, y in CENTERS:
        strip -= hw.cylinder(x, y, -1, 3.2, 4)
    return strip


def validate(face, tray):
    original, glass, rear = hw.module()
    candidate = Manifold.cube([hw.PCB_W, hw.PCB_H, hw.PCB_T])
    for x, y in CENTERS:
        candidate -= hw.cylinder(x, y, -1, hw.HOLE_D, 4)
        rear -= hw.cylinder(x, y, -5, v2.BOSS, 6)
    clear = v2.clear
    clear(face, tray)
    clear(tray, rear)
    for part in (face, tray):
        for obstacle in (candidate, hw.glass_box(v3.EDGE_GAP, hw.RISE+v2.GAP),
                         v3.port(v3.USB_WIDTH, v3.USB_BOTTOM, v3.USB_TOP),
                         v3.window(v3.LEFT, v3.RIGHT, v3.UPPER, v3.LOWER)):
            clear(part, obstacle)
    for x, y in CENTERS:
        shaft = hw.cylinder(x, y, v2.SEAT-v2.SCREW, 3, v2.SCREW)
        head = hw.cylinder(x, y, v2.SEAT, 5.7, 2.5)
        clear(shaft+head, face+tray+candidate)
        assert (shaft ^ original).volume() > 0
        clear(hw.cylinder(x, y, -v2.DEPTH, v2.PILOT, v2.DEPTH+.01), tray)
        floor = hw.cylinder(x, y, -v2.DEPTH-1, v2.PILOT, 1)
        assert (floor-tray).volume() < 1e-6
        for part, z, outer, inner in [(face, v2.SEAT-.2, 5.7, v2.BORE_D),
                                      (face, hw.PCB_T, v2.POST_D, hw.HOLE_D),
                                      (tray, -.2, v2.BOSS, v2.MOUTH)]:
            ring = hw.cylinder(x,y,z,outer,.2) - hw.cylinder(x,y,z,inner,.2)
            assert (ring-part).volume() < 1e-6
    prior = mount.base()
    below = v3.box(-5, 95, -5, 60, mount.BACK-1, v2.BACK+v2.FLOOR)
    clear((prior-tray)+(tray-prior), below)
    assert 2.5 < RECESS and v2.INSERT['insert_length'] <= v2.SCREW-v2.SEAT < v2.DEPTH


def main():
    face, tray = front(CENTERS), base()
    validate(face, tray)
    report = dict(pitch_mm=PITCH, centers_mm=CENTERS, face_thickness_mm=SKIN,
                  recess_depth_mm=round(RECESS,2), screw_engagement_mm=v2.SCREW-v2.SEAT,
                  original_pcb_m3_clear=False, candidate_pattern_m3_clear=True,
                  rear_mount_unchanged=True, physical_fit_verified=True,
                  fit_scope='User confirmed v5 operation and alignment on their Fanatec wheelbase.',
                  usb_c_fit='Supplied and slim plugs fit. Some bulky plug housings prevent seating.')
    for name, part in [('front', face), ('base', tray)]:
        export(part, name+'_v5_assembly')
        oriented = part if name=='front' else part.translate([v3.BORDER,v3.BORDER,-mount.BACK])
        mesh = export(oriented, name+'_v5_print', name=='front')
        assert np.allclose(mesh.bounds[0],0)
        report[name+'_size_mm'] = mesh.extents.round(4).tolist()
    export(gauge(), 'pcb_fit_v5_print')
    (ROOT/'validation_v5.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    main()
