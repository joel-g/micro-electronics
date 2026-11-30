"""Minimal TFT face-fit coupon, using the user's measured front-view coordinates."""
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
THICKNESS = 2.4
GAP = 0.3
HOLE_DIAMETER = 3.4

# A 3 mm outer border around the 85 x 50 mm PCB, with rounded outer corners.
outline = CrossSection.square([85, 50], center=True).offset(3, circular_segments=64)
plate = outline.extrude(THICKNESS).translate([42.5, 25, 0])
aperture = Manifold.cube([69 + 2 * GAP, 50 + 2 * GAP, THICKNESS + 2]).translate([10 - GAP, -GAP, -1])
plate -= aperture
for x, y in HOLES:
    plate -= Manifold.cylinder(THICKNESS + 2, HOLE_DIAMETER / 2, circular_segments=64).translate([x, y, -1])
plate = plate.simplify(0.001)
assert len(plate.decompose()) == 1
raw = plate.to_mesh64()
model = trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)
assert model.is_watertight and model.is_volume
# Supplied orientation lies flat at Z=0. Upper surface mates against PCB front.
model.apply_translation([3, 3, 0])
path = ROOT / 'face_fit_v1_print.stl'
model.export(path)
loaded = trimesh.load(path)
assert loaded.is_watertight and loaded.is_volume
# With PCB front at Z=0 the glass passes through the entire coupon.
glass = Manifold.cube([69, 50, 4]).translate([10, 0, 0])
assert abs((plate ^ glass).volume()) < 1e-6
report = {
    'watertight': True,
    'connected_solids': 1,
    'outer_dimensions_mm': [91, 56, THICKNESS],
    'glass_aperture_mm': [69.6, 50.6],
    'glass_clearance_per_side_mm': GAP,
    'hole_diameter_mm': HOLE_DIAMETER,
    'hole_centers_from_pcb_upper_left_mm': HOLES,
    'print_coordinate_offset_mm': [3, 3, 0],
    'glass_intersection_mm3': 0,
    'physical_fit_verified': False,
}
(ROOT / 'face_fit_validation.json').write_text(json.dumps(report, indent=2) + '\n')
fig, ax = plt.subplots(figsize=(10, 6))
ax.add_patch(FancyBboxPatch((-3, -3), 91, 56, boxstyle='round,pad=0,rounding_size=3', facecolor='#91a9b6', edgecolor='#344854'))
ax.add_patch(Rectangle((9.7, -.3), 69.6, 50.6, facecolor='white', edgecolor='#344854'))
for x, y in HOLES:
    ax.add_patch(Circle((x, y), HOLE_DIAMETER / 2, facecolor='white', edgecolor='#344854'))
ax.set(xlim=(-8, 93), ylim=(59, -9), xlabel='X from PCB left (mm)', ylabel='Y from PCB top (mm)', title='Face-fit coupon · 91 × 56 × 2.4 mm')
ax.set_aspect('equal')
ax.text(44.5, 24, 'Glass opening\n69.6 × 50.6 mm', ha='center', va='center', fontsize=14)
fig.tight_layout()
fig.savefig(ROOT / 'face_fit_preview.png', dpi=160)
print(json.dumps(report, indent=2))
