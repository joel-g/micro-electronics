"""AMPS heat-set revision 4 of the primitive-based RD1 clock insert. Millimeters, source STL axes.
The reference mesh is never loaded by this builder.
"""
from pathlib import Path
import json
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/crv-mpl')
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, Mesh64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent
P = json.loads((ROOT / 'parameters_amps_heatset_v4.json').read_text())

def box(x0,x1,y0,y1,z0,z1):
    return Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])

def rounded(w,h,r):
    return CrossSection.square([w-2*r,h-2*r],center=True).offset(r,circular_segments=64)

def face(shape):
    s,c = np.sin(np.radians(P['face_angle_deg'])),np.cos(np.radians(P['face_angle_deg']))
    # Face local U right, V along face, W outward normal.
    v,d = P['face_center_v'],P['face_plane_distance']
    return shape.transform([[1,0,0,29],[0,c,s,c*v+s*d],[0,-s,c,-s*v+c*d]])

# Measured side shoulder profile, simplified across the width.
profile = [(11,-6),(49.5,-6),(49.5,14),(45.279,16.074),
           (41.010,18.048),(36.696,19.921),(32.339,21.693),
           (27.941,23.361),(23.506,24.926),(19.035,26.386),
           (14.531,27.741),(11,28.723)]
body = CrossSection([profile]).extrude(58).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]])
body -= box(3,55,14,46.5,-7,17)
# Rounded face is an analytic approximation to the reference's curved face.
frame = face(rounded(P['face_width'],P['face_height'],P['face_radius']).extrude(5).translate([0,0,-5]))
part = body + frame
opening = rounded(P['opening_width'],P['opening_height'],3).extrude(100).translate([0,0,-70])
part -= face(opening)
# Solid, closed-back bosses accept inserts from the front face.
for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2]:
    for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]:
        pad=Manifold.cylinder(P['insert_boss_depth']-.1,P['insert_boss_diameter']/2,circular_segments=64).translate([u,v,-P['insert_boss_depth']])
        part += face(pad)
# Mounting ears use measured hole locations and thicknesses with rectangular outlines.
# Rear ear at (5,55.5), z=-6..-3.5.
part += box(0,11,49.4,60.5,-6,-3.5)
# Raised ear at (53,5), z=12..15.
part += box(47,58,0,11.1,12,15)
for x,y,z0,z1 in P['rear_mounts']:
    part -= Manifold.cylinder(z1-z0+2,2.65,circular_segments=96).translate([x,y,z0-1])
# Blind pilot pockets, including a short lead-in for flush installation.
for u in [-19,19]:
    for v in [-15,15]:
        pocket=Manifold.cylinder(P['insert_pocket_depth']+.01,P['insert_pilot_diameter']/2,circular_segments=64).translate([u,v,-P['insert_pocket_depth']])
        lead=Manifold.cylinder(P['insert_lead_depth']+.01,P['insert_pilot_diameter']/2,P['insert_lead_diameter']/2+.01,circular_segments=64).translate([u,v,-P['insert_lead_depth']])
        part -= face(pocket+lead)
penetration=P['mounting_screw_length']-P['mating_wall_thickness']
assert P['insert_length'] <= penetration < P['insert_pocket_depth']
assert P['insert_boss_depth']-P['insert_pocket_depth'] >= 1.5
part = part.simplify(0.0001)
mesh=part.to_mesh64()
model=trimesh.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts,process=False)
assert model.is_watertight and model.is_volume
assert len(part.decompose()) == 1
model.export(ROOT/'dash_insert_amps_heatset_v4_assembly.stl',file_type='stl_ascii')
# Face-down orientation, followed by translation onto the build plate.
s,c=np.sin(np.radians(P['face_angle_deg'])),np.cos(np.radians(P['face_angle_deg']))
print_mesh=model.copy()
rotation=np.eye(4);rotation[:3,:3]=[[1,0,0],[0,-c,s],[0,-s,-c]]
print_mesh.apply_transform(rotation)
print_mesh.apply_translation(-print_mesh.bounds[0])
print_mesh.export(ROOT/'dash_insert_amps_heatset_v4_print.stl',file_type='stl_ascii')
for name in ['dash_insert_amps_heatset_v4_assembly.stl', 'dash_insert_amps_heatset_v4_print.stl']:
    exported = trimesh.load(ROOT / name)
    assert exported.is_watertight and exported.is_volume, name
# Check the nominal screw shaft and closed pocket floor after export.
exported=trimesh.load(ROOT/'dash_insert_amps_heatset_v4_assembly.stl')
actual=Manifold(Mesh64(exported.vertices,np.asarray(exported.faces,dtype=np.uint64)))
for u in [-19,19]:
    for v in [-15,15]:
        shaft=face(Manifold.cylinder(penetration,1.5,circular_segments=64).translate([u,v,-penetration]))
        assert abs((actual ^ shaft).volume()) < 1e-6
        floor=face(Manifold.cylinder(1,1.5,circular_segments=64).translate([u,v,-P['insert_pocket_depth']-1.1]))
        assert abs((floor-actual).volume()) < 1e-6
report={'watertight':True,'positive_volume':True,'connected_solids':1,
        'amps_pattern_mm':[38,30],'heat_set_insert_mm':{'outside_diameter':5,'length':4},
        'pilot_diameter_mm':P['insert_pilot_diameter'],'pilot_size_provisional':False,
        'pocket_depth_mm':P['insert_pocket_depth'],'closed_floor_minimum_mm':1.8,
        'screw_penetration_mm':penetration,'bottom_clearance_mm':P['insert_pocket_depth']-penetration,
        'physical_fit_verified':True,'installed_insert_retention_verified':False,
        'heat_set_installation_fit_verified':True,'in_vehicle_mount_fit_verified':True,
        # User-reported fit evidence; retention strength was not measured.
        'physical_validation':{'date': '2026-12-05', 'source': 'user report', 'revision': 'amps_heatset_v4', 'report': 'The threaded inserts worked perfectly and it mounts perfectly in the car.', 'scope': ['heat-set insert fit', 'clock insert in-car mounting fit'], 'not_verified': ['quantified insert retention strength', 'long-term durability']}}
# Small pilot-fit strip. Left to right, 4.4, 4.5 and 4.6 mm holes.
coupon=box(0,36,0,8,0,1.6)
for x,diameter in [(6,4.4),(18,4.5),(30,4.6)]:
    coupon += Manifold.cylinder(7,3.6,circular_segments=64).translate([x,4,0])
    coupon -= Manifold.cylinder(5.21,diameter/2,circular_segments=64).translate([x,4,-.01])
    coupon -= Manifold.cylinder(.3,2.6,diameter/2,circular_segments=64).translate([x,4,0])
raw=coupon.to_mesh64()
cm=trimesh.Trimesh(raw.vert_properties[:,:3],raw.tri_verts,process=False)
assert cm.is_watertight and cm.is_volume
cm.export(ROOT/'heatset_fit_check_v4_print.stl')
loaded=trimesh.load(ROOT/'heatset_fit_check_v4_print.stl')
assert loaded.is_watertight and loaded.is_volume
(ROOT/'validation_amps_heatset_v4.json').write_text(json.dumps(report,indent=2)+'\n')
fig=plt.figure(figsize=(13,6))
for i,(elev,azim,title) in enumerate([(30,-65,'Front and mounting ears'),(-25,115,'Open rear and screw mounts')],1):
    ax=fig.add_subplot(1,2,i,projection='3d')
    ax.add_collection3d(Poly3DCollection(model.triangles,facecolors='#607f91',shade=True))
    ax.set(xlim=(-3,61),ylim=(-3,64),zlim=(-9,38),xlabel='X (mm)',ylabel='Y (mm)',zlabel='Z (mm)',title=title)
    ax.set_box_aspect((64,67,47));ax.view_init(elev=elev,azim=azim)
fig.tight_layout();fig.savefig(ROOT/'preview_amps_heatset_v4.png',dpi=170);plt.close(fig)
print(json.dumps(report,indent=2))
