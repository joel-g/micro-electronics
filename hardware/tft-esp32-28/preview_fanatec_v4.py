"""Front sections at the top screw stop. Compare reach below the M6 axis."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from build_fanatec_v4 import arm, HIGH, old, short, v3, ROOT

ink = '#183347'
fig, ax = plt.subplots(figsize=(8,4.6))
x = old.AXES[0]
for i, (name, solid, high) in enumerate([
        ('V2',short.arm(x),short.HIGH), ('V3',v3.arm(x),v3.HIGH), ('V4',arm(x),HIGH)]):
    center = 40*i
    for poly in solid.slice(short.PLANE+1).to_polygons():
        ax.fill(poly[:,0]-x+center, poly[:,1]-high, ec=ink,
                fc=('white' if poly[:,0].min()>x-7 else
                    ('#efac56' if i==2 else '#94c6ce')))
    ax.add_patch(Circle((center,0),3,fc=ink))
    tip = solid.bounding_box()[1]-high
    ax.annotate('',(center+11,0),(center+11,tip),arrowprops=dict(arrowstyle='<->',color=ink))
    ax.text(center+13,tip/2,f'{-tip:g} mm',va='center',color=ink)
    ax.text(center,42,name,ha='center',weight='bold',color=ink)
ax.axhline(0,color=ink,ls='--',lw=.8)
ax.axhline(-29,color=ink,ls=':',lw=.8)
ax.set_ylim(-32,48)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title('Leg reach below the M6 bolt at the lowest display setting',color=ink,weight='bold')
fig.tight_layout()
fig.savefig(ROOT/'preview_fanatec_v4.png',dpi=135,bbox_inches='tight')
