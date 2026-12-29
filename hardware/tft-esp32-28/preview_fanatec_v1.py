"""Sections through the assembled solids, viewed from the driver and side."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle, Circle
import numpy as np

import build_fanatec_v1 as m

ink, shell, arm, wheel = '#183347', '#94c6ce', '#efac56', '#e2e9ec'
face, tray = m.v3.front(), m.base()
arms = m.arm(m.AXES[0])+m.arm(m.AXES[1])
fig, (a,b) = plt.subplots(1,2,figsize=(10,6))
y = m.HIGH_END-10


def draw(ax, section, color):
    paths = [Path(np.vstack([p,p[0]]), closed=True) for p in section.to_polygons()]
    ax.add_patch(PathPatch(Path.make_compound_path(*paths),fc=color,ec=ink,lw=1))


for ax in (a,b):
    ax.axis('off')
    ax.set_aspect('equal')
    ax.set_ylim(-107,65)
a.set_xlim(-42,128)
a.set_title('Driver view   /   Mid-height', color=ink, weight='bold')
a.add_patch(Rectangle((-37,y-60),160,90, fc=wheel,ec=ink))
a.add_patch(Circle((43,y-50),27,fc='white',ec=ink))
draw(a,arms.slice(m.BACK-1),arm)
draw(a,arms.slice(m.PLANE+1),arm)
for x in m.AXES:
    a.add_patch(Circle((x,y),6,fc=ink))
    a.add_patch(Circle((x,y),2.6,fc=wheel))
a.text(38,y,'56 mm',ha='center',va='center',color=ink)
a.add_patch(Rectangle((0,0),86,50,fc="white"))
draw(a,face.slice(m.v2.TOP-.2),shell)
a.text(40.5,25,'V3 front',ha='center',va='center',color=ink,size=13)
a.annotate('',(61,m.HIGH_END),(61,m.LOW_END),arrowprops=dict(arrowstyle='<->',color=ink))
a.text(56,y,'20 mm',ha='right',va='center',color=ink,rotation=90)
b.set_xlim(-94,64)
b.set_title('Side view   /   Wheel to the right',color=ink,weight='bold')
b.add_patch(Rectangle((-100,y-60),100+m.PLANE,90,fc=wheel,ec=ink))
b.text(-39,y-2,'Wheelbase',ha='center',color=ink)
b.plot([m.PLANE]*2,[y+30,60],lw=1,ls='--',color=ink)
# Horizontal axis is +Z. Cut slightly off the fastener axis for a solid profile.
for part, color in [(arms,arm),(tray,shell),(face,ink)]:
    draw(b,part.rotate([0,-90,0]).slice(m.AXES[0]+5).mirror([1,0]),color)
b.annotate('Flush face', (m.PLANE,28),(20,40), color=ink,arrowprops=dict(arrowstyle='->'))
b.annotate('V4 base',(-10,34),(-65,44),color=ink,arrowprops=dict(arrowstyle='->'))
b.annotate('Arm',(-5,-6),(-65,-16),color=ink,arrowprops=dict(arrowstyle='->'))
b.add_patch(Rectangle((m.PLANE+6,y-5),6,10,fc=ink))
fig.tight_layout()
fig.savefig(m.ROOT/'preview_fanatec_v1.png',dpi=125,bbox_inches='tight')
