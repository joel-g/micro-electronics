"""Front elevation and section through the upper mounting holes."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

import module_v1 as hw
from build_face_fit_v1 import ROOT, BORDER, FACE, POST_H, POST_D, GLASS_GAP, BORE_D, TOP

ink, plastic, board, screen = '#163247', '#97bed2', '#208573', '#19394e'
fig, (front, section) = plt.subplots(1, 2, figsize=(12, 4.6))
for ax in (front, section):
    ax.axis('off')
    ax.set_xlim(-6, 93)

front.set_aspect('equal')
front.set_ylim(57, -7)
front.add_patch(FancyBboxPatch((-BORDER, -BORDER), hw.PCB_W + 2*BORDER, hw.PCB_H + 2*BORDER,
                               boxstyle=f'round,pad=0,rounding_size={BORDER}', fc=plastic, ec=ink))
front.add_patch(Rectangle((hw.GLASS_X-GLASS_GAP, -GLASS_GAP), hw.GLASS_W+2*GLASS_GAP,
                          hw.GLASS_H+2*GLASS_GAP, fc='white'))
front.add_patch(Rectangle((hw.GLASS_X, 0), hw.GLASS_W, hw.GLASS_H, fc=screen))
for xy in hw.HOLES:
    front.add_patch(Circle(xy, POST_D/2, fill=False, ec=ink, ls='--', lw=.8))
    front.add_patch(Circle(xy, BORE_D/2, fc='white', ec=ink))
front.text(43, 24, f'{hw.GLASS_W} × {hw.GLASS_H:g} mm glass', ha='center', color='white', size=14)
front.text(43, 29, f'{GLASS_GAP} mm gap per edge', ha='center', color='white')
front.text(82, 25, 'USB-C', rotation=90, ha='center', va='center', color=ink)
front.set_title('Front   /   Integrated ESP32 TFT   ·   v1', color=ink, weight='bold')
section.set_ylim(-5, 12)
edge = hw.HOLES[0][0]
for x, _ in hw.HOLES[:2]:
    for sign in (-1, 1):
        for inner, outer, z, h, color in [
            (hw.HOLE_D/2, edge, 0, hw.PCB_T, board),
            (BORE_D/2, POST_D/2, hw.PCB_T, POST_H, plastic),
            (BORE_D/2, edge+BORDER if (x < hw.PCB_W/2) == (sign < 0)
             else hw.GLASS_X-GLASS_GAP-edge, TOP-FACE, FACE, plastic)]:
            section.add_patch(Rectangle((x+sign*inner, z), sign*(outer-inner), h, fc=color))
section.add_patch(Rectangle((2*edge, 0), hw.PCB_W-4*edge, hw.PCB_T, fc=board))
section.add_patch(Rectangle((hw.GLASS_X, hw.PCB_T), hw.GLASS_W, hw.RISE, fc=screen))
section.text(43, 3.5, 'Glass', ha='center', color='white')
section.text(43, .55, 'PCB', ha='center', color='white')
section.annotate(f'{POST_H} mm post', (2, 3), (10, 9), arrowprops=dict(arrowstyle='->'), color=ink)
section.annotate(f'{FACE:g} mm face', (84, 5), (58, 9), arrowprops=dict(arrowstyle='->'), color=ink)
section.text(43, -2, 'Open rear   ·   Check nut clearance on the board', ha='center', color=ink)
section.set_title('Upper screw section   /   Vertical scale enlarged', color=ink, weight='bold')
fig.tight_layout()
fig.savefig(ROOT / 'face_fit_v1_preview.png', dpi=120)
