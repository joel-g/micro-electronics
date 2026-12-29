"""Compare actual side sections at minimum height relative to the M6 axis."""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import build_fanatec_v2 as new
from build_fanatec_v2 import old

ink, blue, orange, grey = '#183347', '#94c6ce', '#efac56', '#e2e9ec'
fig, axes = plt.subplots(1, 2, figsize=(9, 6))
x = old.AXES[0]
profiles = [
    (axes[0], old.arm(x), old.HIGH_END, old.PLANE, 'V1   /   Original'),
    (axes[1], new.arm(x), new.HIGH, new.PLANE, 'V2   /   Short and flush')]
filename = 'preview_fanatec_v2.png'
h = new.TOP_ABOVE_AXIS
if '--v3' in sys.argv:
    import build_fanatec_v3 as lower
    profiles = [(axes[0], new.arm(x), new.HIGH, new.PLANE, 'V2   /   38 mm minimum'),
                (axes[1], lower.arm(x), lower.HIGH, new.PLANE, 'V3   /   33 mm minimum')]
    h = lower.LOCAL_TOP
    filename = 'preview_fanatec_v3.png'
    fig.text(.5, .03, 'Assumed wheelbase height under each arm is 26 mm above bolt center',
             ha='center', color=ink)
for ax, part, y, z, title in profiles:
    ax.axis('off')
    ax.set_aspect('equal')
    ax.set(xlim=(-68, 47), ylim=(-34, 120))
    ax.set_title(title, weight='bold', color=ink)
    g = new.GUSSET
    ax.add_patch(Polygon([(-68,-34),(0,-34),(0,h-g),(-g,h),(-68,h)],fc=grey,ec=ink))
    ax.text(-51, 9, 'Wheelbase', ha='center', color=ink)
    for solid, color in [(part,orange),(old.base(),blue),(old.v3.front(),ink)]:
        cut = x-5.5 if color == ink else x+5
        section = solid.rotate([0,-90,0]).slice(cut).mirror([1,0])
        for poly in section.to_polygons():
            ax.fill(poly[:,0]-z, poly[:,1]-y, fc=color, ec=ink)
    ax.add_patch(Rectangle((6,-5),6,10,fc=ink))
    ax.plot([6,6],[old.BOTTOM-y-1,116], ls='--',lw=1,color=ink)
    ax.text(16,0,'M6',va='center',color=ink)
    ax.annotate('Bezel', (old.PLANE-z,25-y), (16,25-y), va='center',color=ink,
                arrowprops=dict(arrowstyle='->',color=ink))
    ax.text(-36,old.BOTTOM-y+8,f'{old.BOTTOM-y:g} mm',ha='right',color=ink,weight='bold')
    ax.annotate('',(-33,old.BOTTOM-y),(-33,0),arrowprops=dict(arrowstyle='<->',color=ink))
    ax.plot([-35,-6],[old.BOTTOM-y]*2,lw=.7,color=ink)
    ax.plot([-35,0],[0,0],lw=.7,color=ink)
fig.suptitle('Lowest setting   /   Case bottom above the M6 bolts',color=ink,weight='bold')
fig.tight_layout(rect=[0,.06,1,1] if '--v3' in sys.argv else None)
fig.savefig(old.ROOT/filename,dpi=130,bbox_inches='tight')
