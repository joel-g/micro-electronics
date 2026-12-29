"""Build revision 1 face coupon and mechanical references in millimeters."""
import json
from pathlib import Path

from manifold3d import CrossSection
import numpy as np
import trimesh

import module_v1 as hw

ROOT = Path(__file__).resolve().parent
BORDER, FACE, POST_H, POST_D = 3.0, 2.0, 2.6, 6.2
GLASS_GAP, BORE_D = 0.4, 3.4
MIC_OPEN = False
TOP = hw.PCB_T + POST_H + FACE


def face_fit():
    outline = CrossSection.square([hw.PCB_W, hw.PCB_H], center=True).offset(
        BORDER, circular_segments=64)
    plate = outline.extrude(FACE).translate([hw.PCB_W / 2, hw.PCB_H / 2, hw.PCB_T + POST_H])
    plate -= hw.glass_box(GLASS_GAP, TOP)
    for x, y in hw.HOLES:
        plate += hw.cylinder(x, y, hw.PCB_T, POST_D, POST_H + .01)
        plate -= hw.cylinder(x, y, 0, BORE_D, TOP + 1)
    if MIC_OPEN:
        plate -= hw.cylinder(hw.MIC_X, hw.MIC_Y, 0, hw.MIC_D, TOP + 1)
    return plate.simplify(.0001)


def export(solid, name, print_orientation=False):
    assert len(solid.decompose()) == 1
    raw = solid.to_mesh64()
    mesh = trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)
    if print_orientation:
        mesh.apply_transform(np.diag([1, -1, -1, 1]))
        mesh.apply_translation(-mesh.bounds[0])
    path = ROOT / f'{name}.stl'
    mesh.export(path)
    loaded = trimesh.load(path)
    assert loaded.is_watertight and loaded.is_volume
    assert np.allclose(loaded.bounds, mesh.bounds, atol=1e-5)
    assert np.isclose(loaded.volume, solid.volume())
    return loaded


def main():
    pcb, glass, rear = hw.module()
    plate = face_fit()
    for obstacle in (pcb, glass, rear, hw.glass_box(GLASS_GAP, TOP)):
        assert abs((plate ^ obstacle).volume()) < 1e-6
    for x, y in hw.HOLES:
        shaft = hw.cylinder(x, y, -1, 3, TOP + 2)
        assert abs((shaft ^ (pcb + plate)).volume()) < 1e-6
        # Verify a full bearing ring outside each PCB hole.
        ring = hw.cylinder(x, y, 0, POST_D, TOP) - hw.cylinder(x, y, 0, hw.HOLE_D, TOP)
        area = ring.volume() / TOP
        assert np.isclose((ring ^ pcb).volume(), area * hw.PCB_T)
        assert np.isclose((ring ^ plate).volume(), area * (POST_H + FACE))
    export(pcb + glass, 'module_v1_assembly')
    export(rear, 'rear_keepout_v1_assembly')
    export(plate, 'face_fit_v1_assembly')
    printed = export(plate, 'face_fit_v1_print', True)
    assert np.allclose(printed.bounds[0], 0)
    report = {
        'all_exports_watertight_single_positive_volume': True,
        'print_size_mm': printed.extents.round(4).tolist(),
        'opening_mm': [hw.GLASS_W + 2 * GLASS_GAP, hw.GLASS_H + 2 * GLASS_GAP],
        'glass_gap_per_side_mm': GLASS_GAP,
        'glass_recess_mm': round(POST_H + FACE - hw.RISE, 3),
        'post_height_mm': POST_H, 'post_diameter_mm': POST_D,
        'bore_diameter_mm': BORE_D, 'hole_centers_mm': hw.HOLES,
        'clear_m3_paths_and_full_bearing_rings': len(hw.HOLES),
        'mic_open': MIC_OPEN,
        'module_overlap_mm3': 0,
        'physical_fit_verified': True,
        'fit_scope': 'User confirmed v1 face fit only. Fasteners and cable unverified.',
    }
    (ROOT / 'face_fit_v1_validation.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report)


if __name__ == '__main__':
    main()
