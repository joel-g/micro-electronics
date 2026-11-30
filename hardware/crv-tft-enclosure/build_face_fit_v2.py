"""Second fit coupon with a masking bezel and PCB standoffs.
Geometry retains v1 PCB coordinates. Preview uses the corrected powered-on view.
"""
from pathlib import Path
import json
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/crv-mpl')
import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

ROOT = Path(__file__).resolve().parent
HOLES = [(6.5, 2.5), (82.5, 2.5), (6.5, 46.5), (82.5, 46.5)]
HOLE_DIAMETER = 3.4
STANDOFF_HEIGHT = 4.3
STANDOFF_RADIUS = 3.1
FACE_THICKNESS = 1.6
TOTAL_HEIGHT = STANDOFF_HEIGHT + FACE_THICKNESS
# Corrected right is legacy left. Insets are measured from actual glass edges.
# Legacy glass X=10..79, Y=0..50 gives aperture X=17..77, Y=2..48.
outline = CrossSection.square([85, 50], center=True).offset(3, circular_segments=64)
bezel = outline.extrude(FACE_THICKNESS).translate([42.5, 25, STANDOFF_HEIGHT])
bezel -= Manifold.cube([60, 46, 10]).translate([17, 2, -1])
for x, y in HOLES:
    bezel += Manifold.cylinder(STANDOFF_HEIGHT + .01, STANDOFF_RADIUS, circular_segments=64).translate([x, y, 0])
    bezel -= Manifold.cylinder(TOTAL_HEIGHT + 2, HOLE_DIAMETER / 2, circular_segments=64).translate([x, y, -1])
bezel = bezel.simplify(.001)
assert len(bezel.decompose()) == 1
raw = bezel.to_mesh64()
model = trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)
assert model.is_watertight and model.is_volume
model.export(ROOT / 'face_fit_v2_assembly.stl')
# Visible face on bed, four standoffs upward. Proper rotation preserves handedness.
print_model = model.copy()
print_model.apply_transform(np.diag([1, -1, -1, 1]))
print_model.apply_translation(-print_model.bounds[0])
print_model.export(ROOT / 'face_fit_v2_print.stl')
for name in ['face_fit_v2_print.stl', 'face_fit_v2_assembly.stl']:
    loaded = trimesh.load(ROOT / name)
    assert loaded.is_watertight and loaded.is_volume
# Confirm nominal glass and the previously tested clearance envelope remain free.
glass = Manifold.cube([69, 50, 4]).translate([10, 0, 0])
clearance = Manifold.cube([69.6, 50.6, 4]).translate([9.7, -.3, 0])
assert abs((bezel ^ glass).volume()) < 1e-6
assert abs((bezel ^ clearance).volume()) < 1e-6
previous = json.loads((ROOT / 'face_fit_validation.json').read_text())
assert previous['hole_centers_from_pcb_upper_left_mm'] == [list(p) for p in HOLES]
assert previous['hole_diameter_mm'] == HOLE_DIAMETER
report = {
    'watertight': True, 'connected_solids': 1,
    'outer_dimensions_mm': [91, 56, TOTAL_HEIGHT],
    'viewing_opening_mm': [60, 46],
    'insets_from_glass_corrected_view_mm': {'left': 2, 'right': 7, 'top': 2, 'bottom': 2},
    'standoff_height_mm': STANDOFF_HEIGHT,
    'standoff_diameter_mm': 2 * STANDOFF_RADIUS,
    'face_thickness_mm': FACE_THICKNESS,
    'glass_axial_clearance_mm': .3,
    'hole_diameter_mm': HOLE_DIAMETER,
    'hole_centers_legacy_coordinates_mm': HOLES,
    'hole_centers_corrected_view_mm': [(85-x, 50-y) for x,y in HOLES],
    'v1_hole_geometry_matches': True,
    'glass_intersection_mm3': 0,
    'physical_fit_verified': False,
}
(ROOT / 'face_fit_v2_validation.json').write_text(json.dumps(report, indent=2)+'\n')
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, title in zip(axes, ['Front · powered-on orientation', 'Standoff locations · front-view projection']):
    ax.add_patch(FancyBboxPatch((-3, -3),91,56,boxstyle='round,pad=0,rounding_size=3',facecolor='#91a9b6',edgecolor='#344854'))
    ax.add_patch(Rectangle((8,2),60,46,facecolor='white',edgecolor='#344854'))
    ax.add_patch(Rectangle((6,0),69,50,fill=False,linestyle='--',edgecolor='#b65e30'))
    for x,y in HOLES:
        center=(85-x,50-y)
        if ax == axes[1]:
            ax.add_patch(Circle(center,STANDOFF_RADIUS,facecolor='#587481',edgecolor='#344854'))
        ax.add_patch(Circle(center,HOLE_DIAMETER/2,facecolor='white',edgecolor='#344854'))
    ax.set(xlim=(-7,92),ylim=(58,-8),title=title,xlabel='X from PCB left (mm)',ylabel='Y from PCB top (mm)')
    ax.set_aspect('equal')
axes[0].text(38,25,'60 × 46 mm\nviewing opening',ha='center',va='center')
axes[1].text(38,25,'Four 4.3 mm standoffs\nDashed outline shows glass',ha='center',va='center')
fig.tight_layout()
fig.savefig(ROOT / 'face_fit_v2_preview.png',dpi=160)
print(json.dumps(report,indent=2))
