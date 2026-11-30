"""Superseded full-enclosure draft with top cable exit.
Current work is build_face_fit.py. Next enclosure revision must route wires
out the rear through the existing clock insert.
Front-view X right, Y down, Z toward viewer.
"""
from pathlib import Path
import os,json,hashlib
os.environ.setdefault('MPLCONFIGDIR','/tmp/crv-mpl')
import numpy as np
import trimesh
from manifold3d import Manifold,CrossSection
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
R=Path(__file__).resolve().parent
I=R.parent/'crv-clock-insert'
P=json.loads((I/'parameters.json').read_text())

def box(x0,x1,y0,y1,z0,z1):
 return Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cyl(x,y,z,h,r,n=64):
 return Manifold.cylinder(h,r,circular_segments=n).translate([x,y,z])
def outline(w,h,r):
 return CrossSection.square([w-2*r,h-2*r],center=True).offset(r,circular_segments=64).translate([42.5,25])
def nut(x,y,z):
 return cyl(x,y,z,2.7,5.8/np.sqrt(3),6)
def mesh(s):
 m=s.simplify(.05).to_mesh64()
 return trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False)

holes=[(6.5,2.5),(82.5,2.5),(6.5,46.5),(82.5,46.5)]
case_holes=[(-5,-5),(90,-5),(-5,55),(90,55)]
# Rear wall z=0..2.4. PCB rear z=22.9, front=24.4, glass front=28.4.
outer=outline(106,71,4)
tray=outer.extrude(29)-outline(101.2,66.2,2).extrude(30).translate([0,0,2.4])
for x,y in holes:
 tray+=cyl(x,y,2.3,20.6,3.8)
 tray-=cyl(x,y,16,8,1.7)
 tray-=nut(x,y,20.2)
# Header clearance also trims the nearby PCB support edges.
header=box(.2,3.8,6.7,43.3,7.6,22.9)
tray-=header
for x,y in case_holes:
 tray+=cyl(x,y,2.3,26.7,4.5)
 tray-=cyl(x,y,22,9,1.7)
 tray-=nut(x,y,26.3)
# Existing insert interface centered beneath the PCB. Four bolt heads inside tray.
mounts=[(42.5+u,25+v) for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2] for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]]
for x,y in mounts: tray-=cyl(x,y,-1,5,1.7)
# Split top-edge cable slot, open during assembly. Rounded at its bottom corners.
slot=CrossSection.square([12,16],center=True).offset(2,circular_segments=48).extrude(10)
# Slot cross-section in XZ, from Z=9 to29, X=-1..15.
slot=slot.transform([[1,0,0,7],[0,0,-1,-5],[0,1,0,19]])
tray-=slot
lid=outer.extrude(2.4).translate([0,0,29])
# Full glass exposure, including its measured horizontal offset.
lid-=box(9.7,79.3,-.3,50.3,28,33)
for x,y in case_holes: lid-=cyl(x,y,28,5,1.7)
# Roof of cable opening has a rounded relief rather than a sharp internal lip.
lid-=box(-1,15,-11,-8.1,28.9,29.5)

pcb=box(0,85,0,50,22.9,24.4)
for x,y in holes: pcb-=cyl(x,y,22,4,1.75)
glass=box(10,79,0,50,24.4,28.4)
ordinary=box(0,85,0,50,19.9,22.9)
# Rear components' XY locations are unknown. Report support intrusions separately.
white=box(32,58,0,18,19.9,22.9)
tray=Manifold.batch_boolean([a for a in tray.decompose() if a.volume()>1e-9], __import__("manifold3d").OpType.Add)
tray=tray.simplify(.005)
lid=lid.simplify(.005)
checks={}
for name,solid in [('tray',tray),('bezel',lid)]:
 assert len(solid.decompose())==1
 m=mesh(solid);assert m.is_watertight and m.is_volume
 m.export(R/f'{name}_assembly.stl',file_type='stl_ascii')
 pm=m.copy()
 if name=='bezel': pm.apply_transform(np.diag([1,-1,-1,1]))
 pm.apply_translation(-pm.bounds[0]);pm.export(R/f'{name}_print.stl',file_type='stl_ascii')
 for suffix in ['assembly','print']:
  loaded=trimesh.load(R/f'{name}_{suffix}.stl');assert loaded.is_watertight and loaded.is_volume
 checks[name]={'watertight':True,'connected_solids':1,'bounds_mm':m.bounds.tolist()}
for name,volume in [('tray_pcb',(tray^pcb).volume()),('tray_glass',(tray^glass).volume()),('tray_header',(tray^header).volume()),('tray_white_connector',(tray^white).volume()),('bezel_glass',(lid^glass).volume()),('tray_bezel',(tray^lid).volume())]:
 checks[name+'_intersection_mm3']=volume
 assert abs(volume)<1e-5,(name,volume)
# Mate assembly coordinates to the unchanged insert front plane.
s,c=np.sin(np.radians(P['face_angle_deg'])),np.cos(np.radians(P['face_angle_deg']))
v,d=P['face_center_v'],P['face_plane_distance']
T=np.array([[1,0,0,29-42.5],[0,c,s,c*(v-25)+s*d],[0,-s,c,-s*(v-25)+c*d],[0,0,0,1]])
for name,solid in [('tray',tray),('bezel',lid)]:
 m=mesh(solid);m.apply_transform(T);m.export(R/f'{name}_vehicle.stl')
checks['rear_clearance_mm']=20.5
checks['glass_to_bezel_axial_gap_mm']=.6
checks['pcb_hole_centers_mm']=holes
checks['mount_pitch_mm']=[P['front_pitch_x'],P['front_pitch_y']]
checks['physical_fit_verified']=False
checks['insert_sha256']=hashlib.sha256((I/'dash_insert_v1_assembly.stl').read_bytes()).hexdigest()
(R/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')
fig=plt.figure(figsize=(14,6))
for index,(title,exploded) in enumerate([('Assembled enclosure',False),('Exploded assembly',True)],1):
 ax=fig.add_subplot(1,2,index,projection='3d')
 triangles=[]
 colors=[]
 for solid,color,shift in [(tray,'#657e8b',0),(pcb,'#30856d',10 if exploded else 0),(glass,'#162b40',10 if exploded else 0),(lid,'#a1b3bd',22 if exploded else 0)]:
  m=mesh(solid);m.apply_translation([0,0,shift]);triangles.extend(m.triangles);colors.extend([to_rgba(color)]*len(m.faces))
 ax.add_collection3d(Poly3DCollection(triangles,facecolors=colors,shade=True))
 ax.set(xlim=(-12,97),ylim=(-12,62),zlim=(0,57),title=title,xlabel='X mm',ylabel='Y mm',zlabel='Z mm')
 ax.set_box_aspect((102,66,57));ax.view_init(50,-65)
fig.tight_layout();fig.savefig(R/'preview.png',dpi=160)
print(json.dumps(checks,indent=2))
