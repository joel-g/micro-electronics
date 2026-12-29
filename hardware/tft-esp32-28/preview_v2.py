"""Draw slices of the actual v2 solids and the nominal fastener stack."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.path import Path
from matplotlib.patches import PathPatch
import numpy as np

import build_enclosure_v2 as model

ink, blue, grey, brass = '#132e40', '#87bbce', '#dae5e9', '#e5ad51'
fig, axes = plt.subplots(1, 3, figsize=(13, 4), width_ratios=[4, 4, 2.6])
face, tray = model.front(), model.base()
pcb, glass, _ = model.hw.module()


def draw(ax, section, color):
    paths = [Path(np.vstack([p, p[0]]), closed=True) for p in section.to_polygons()]
    ax.add_patch(PathPatch(Path.make_compound_path(*paths), fc=color, ec=ink, lw=.7))


for ax in axes:
    ax.set_aspect('equal')
    ax.axis('off')
for ax in axes[:2]:
    ax.set(xlim=(-5, 91), ylim=(55, -5))
a, b, c = axes
a.set_title('Front  /  Recessed M3 heads', color=ink)
draw(a, face.slice(model.SEAT - .1), grey)
draw(a, face.slice(model.TOP - .1), blue)
a.text(43, 23, '64.3 × 47 mm', ha='center', color=ink, size=14)
a.text(43, 29, 'Viewing opening', ha='center', color=ink)
b.set_title('Base  /  Check rear component clearance', color=ink)
draw(b, tray.slice(model.BACK + 1), grey)
draw(b, tray.slice(-.01), brass)
draw(b, tray.slice(1), blue)
b.text(43, 24, 'Ø7.2 mm supports', ha='center', color=ink, size=13)
b.text(43, 30, 'Ø4.6 mm pilots', ha='center', color=ink)
b.text(86, 25, 'USB-C', rotation=90, va='center', ha='center', color=ink)

c.set_title('Section  /  Upper left', color=ink)
c.set(xlim=(-4, 17), ylim=(-10, 12))
for part, color in [(face, blue), (tray, blue), (pcb, '#46b098'), (glass, ink)]:
    draw(c, part.rotate([-90, 0, 0]).slice(-model.hw.HOLES[0][1]), color)
x = model.hw.HOLES[0][0]
for width, height, start, color in [(5, 4, -4, brass), (3, model.SCREW, model.SEAT-model.SCREW, grey),
                                    (5.7, 3, model.SEAT, grey)]:
    c.add_patch(Rectangle((x-width/2, start), width, height, fc=color, ec=ink, lw=.6))
c.text(12.5, 3.4, 'Glass', ha='center', color='white')
c.annotate('M3 insert', (6.6, -2), (9, -3.5), color=ink, arrowprops=dict(arrowstyle='->'))
fig.tight_layout()
fig.savefig(model.ROOT / 'preview_v2.png', dpi=120, bbox_inches='tight')
