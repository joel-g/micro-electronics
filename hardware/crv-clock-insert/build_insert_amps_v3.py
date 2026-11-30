"""AMPS revision 3 of the primitive-based RD1 clock insert. Millimeters, source STL axes.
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
P = json.loads((ROOT / 'parameters_amps_v3.json').read_text())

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
# Pads extend into the opening at its corners and provide accessible M3 through holes.
for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2]:
    for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]:
        pad=Manifold.cylinder(5.5,3.6,circular_segments=64).translate([u,v,-5.6])
        part += face(pad)
        # Radial side-loading channel, with parallel flats to restrain an M3 nut.
        angle=float(np.degrees(np.arctan2(v,u)))
        distance=float(np.hypot(u,v))
        pocket_z=-P['nut_pocket_front_depth']-P['nut_pocket_depth']
        pocket=Manifold.cylinder(P['nut_pocket_depth'],P['nut_across_flats']/np.sqrt(3),circular_segments=6).translate([distance,0,pocket_z])
        channel=box(0,distance,-P['nut_across_flats']/2,P['nut_across_flats']/2,pocket_z,-P['nut_pocket_front_depth'])
        part -= face((pocket+channel).rotate([0,0,angle]))
# Mounting ears use measured hole locations and thicknesses with rectangular outlines.
# Rear ear at (5,55.5), z=-6..-3.5.
part += box(0,11,49.4,60.5,-6,-3.5)
# Raised ear at (53,5), z=12..15.
part += box(47,58,0,11.1,12,15)
for x,y,z0,z1 in P['rear_mounts']:
    part -= Manifold.cylinder(z1-z0+2,2.65,circular_segments=96).translate([x,y,z0-1])
# Cut through the completed insert, including factory tabs added above.
# Revision 2 added its tabs after drilling, refilling one AMPS shaft path.
for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2]:
    for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]:
        bore=Manifold.cylinder(100,P['front_hole_diameter']/2,circular_segments=64).translate([u,v,-70])
        part -= face(bore)
bolt_checks=[]
for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2]:
    for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]:
        shaft=face(Manifold.cylinder(P['bolt_path_check_depth'],1.5,circular_segments=64).translate([u,v,-P['bolt_path_check_depth']]))
        overlap=abs((part ^ shaft).volume())
        assert overlap < 1e-6
        bolt_checks.append({'u_mm':u,'v_mm':v,'shaft_depth_mm':P['bolt_path_check_depth'],'intersection_mm3':overlap})
for u in [-P['front_pitch_x']/2,P['front_pitch_x']/2]:
    for v in [-P['front_pitch_y']/2,P['front_pitch_y']/2]:
        angle=float(np.degrees(np.arctan2(v,u)))
        distance=float(np.hypot(u,v))
        for travel in np.linspace(0,distance,25):
            nut=Manifold.cylinder(2.4,5.5/np.sqrt(3),circular_segments=6).translate([travel,0,-4.65]).rotate([0,0,angle])
            assert abs((part ^ face(nut)).volume()) < 1e-6
part = part.simplify(0.0001)
mesh=part.to_mesh64()
model=trimesh.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts,process=False)
assert model.is_watertight and model.is_volume
assert len(part.decompose()) == 1
model.export(ROOT/'dash_insert_amps_v3_assembly.stl',file_type='stl_ascii')
# Face-down orientation, followed by translation onto the build plate.
s,c=np.sin(np.radians(P['face_angle_deg'])),np.cos(np.radians(P['face_angle_deg']))
print_mesh=model.copy()
rotation=np.eye(4);rotation[:3,:3]=[[1,0,0],[0,-c,s],[0,-s,-c]]
print_mesh.apply_transform(rotation)
print_mesh.apply_translation(-print_mesh.bounds[0])
print_mesh.export(ROOT/'dash_insert_amps_v3_print.stl',file_type='stl_ascii')
for name in ['dash_insert_amps_v3_assembly.stl', 'dash_insert_amps_v3_print.stl']:
    exported = trimesh.load(ROOT / name)
    assert exported.is_watertight and exported.is_volume, name
# Recheck shaft clearance on the exported mesh and reproduce the old obstruction.
old_mesh=trimesh.load(ROOT/'dash_insert_amps_v2_assembly.stl')
old=Manifold(Mesh64(old_mesh.vertices,np.asarray(old_mesh.faces,dtype=np.uint64)))
new_mesh=trimesh.load(ROOT/'dash_insert_amps_v3_assembly.stl')
new=Manifold(Mesh64(new_mesh.vertices,np.asarray(new_mesh.faces,dtype=np.uint64)))
for check in bolt_checks:
    u,v=check['u_mm'],check['v_mm']
    shaft=face(Manifold.cylinder(P['bolt_path_check_depth'],1.5,circular_segments=64).translate([u,v,-P['bolt_path_check_depth']]))
    check['v2_intersection_mm3']=abs((old ^ shaft).volume())
    check['exported_v3_intersection_mm3']=abs((new ^ shaft).volume())
    assert check['exported_v3_intersection_mm3'] < 1e-6
assert any(check['v2_intersection_mm3'] > 1 for check in bolt_checks)
# Conservatively bound the elliptical bore at each factory tab face.
webs=[]
for mx,my,z0,z1 in P['rear_mounts']:
    for u in [-19,19]:
        for v in [-15,15]:
            y=c*(P['face_center_v']+v)+s*P['face_plane_distance']
            z=-s*(P['face_center_v']+v)+c*P['face_plane_distance']
            for level in [z0,z1]:
                bore_y=y+s*(level-z)/c
                webs.append(float(np.hypot(29+u-mx,bore_y-my)-2.65-P['front_hole_diameter']/2/c))
assert min(webs) > 2
report={'watertight':bool(model.is_watertight),'positive_volume':bool(model.is_volume),
        'connected_solids':len(part.decompose()),'bounds_mm':model.bounds.tolist(),
        'volume_mm3':float(model.volume),'physical_fit_verified':False,'amps_pattern_mm':[38,30],'nut_insertion_paths_clear':True,
        'bolt_path_checks':bolt_checks,'minimum_factory_hole_web_bound_mm':min(webs),
        'reference_geometry':'independent analytic reconstruction; face and ear outlines simplified'}
(ROOT/'validation_amps_v3.json').write_text(json.dumps(report,indent=2)+'\n')
fig=plt.figure(figsize=(13,6))
for i,(elev,azim,title) in enumerate([(30,-65,'Front and mounting ears'),(-25,115,'Open rear and screw mounts')],1):
    ax=fig.add_subplot(1,2,i,projection='3d')
    ax.add_collection3d(Poly3DCollection(model.triangles,facecolors='#607f91',shade=True))
    ax.set(xlim=(-3,61),ylim=(-3,64),zlim=(-9,38),xlabel='X (mm)',ylabel='Y (mm)',zlabel='Z (mm)',title=title)
    ax.set_box_aspect((64,67,47));ax.view_init(elev=elev,azim=azim)
fig.tight_layout();fig.savefig(ROOT/'preview_amps_v3.png',dpi=170);plt.close(fig)
print(json.dumps(report,indent=2))
