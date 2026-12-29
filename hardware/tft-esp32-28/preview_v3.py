"""Draw slices of the actual v2 solids and side opening."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
import numpy as np

import build_enclosure_v3 as model

ink, blue, grey, brass = '#132e40', '#87bbce', '#dae5e9', '#e5ad51'
fig, axes = plt.subplots(1, 3, figsize=(13, 4), width_ratios=[4, 4, 2.6])
face, tray = model.front(), model.base()



def draw(ax, section, color):
    paths = [Path(np.vstack([p, p[0]]), closed=True) for p in section.to_polygons()]
    ax.add_patch(PathPatch(Path.make_compound_path(*paths), fc=color, ec=ink, lw=.7))


for ax in axes:
    ax.set_aspect('equal')
    ax.axis('off')
for ax in axes[:2]:
    ax.set(xlim=(-5, 91), ylim=(55, -5))
a, b, c = axes
a.set_title('Front  /  Offset window', color=ink)
draw(a, face.slice(model.v2.SEAT - .1), grey)
draw(a, face.slice(model.v2.TOP - .1), blue)
a.text(40.5, 23, '61.3 × 47 mm', ha='center', color=ink, size=14)
a.text(40.5, 29, 'Viewing opening', ha='center', color=ink)
b.set_title('Base  /  Smooth walls', color=ink)
draw(b, tray.slice(model.v2.BACK + 1), grey)
draw(b, tray.slice(-.01), brass)
draw(b, tray.slice(1), blue)
b.text(43, 24, '86.5 × 50.5 mm cavity', ha='center', color=ink, size=13)
b.text(43, 30, '0.25 mm per edge', ha='center', color=ink)
b.text(86, 25, 'USB-C', rotation=90, va='center', ha='center', color=ink)

c.set_title('USB-C  /  Side section', color=ink)
c.set(xlim=(10, 40), ylim=(-11, 13))
# Rotate X into Z and Y into X, so the section axes are Y and Z.
for part, color in [(face, blue), (tray, grey)]:
    side = part.rotate([0, -90, 0]).rotate([0, 0, -90])
    draw(c, side.slice(model.WALL_X + 1), color)
c.text(25, 7, 'Front', ha='center', color=ink)
c.text(25, -7, 'Base', ha='center', color=ink)
c.text(25, -.6, '11 × 7.85\nmm', va='center', ha='center', color=ink)
fig.tight_layout()
fig.savefig(model.ROOT / 'preview_v3.png', dpi=120, bbox_inches='tight')
