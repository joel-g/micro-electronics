"""Nilight wedge. All dimensions in mm. Run with assertions enabled."""
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import trimesh
from manifold3d import Manifold as Solid, Mesh64

ROOT = Path(__file__).resolve().parent
p = SimpleNamespace(**json.loads((ROOT / 'parameters_v2.json').read_text()))
W, H, T = p.faceplate_width, p.faceplate_height, p.faceplate_thickness
D, R = p.max_enclosure_depth, p.max_rear_height
wall, floor = p.wall_thickness, p.base_thickness
assert p.equal_faceplate_angles and p.insert_thread == 'M3'
assert p.cable_exit_side in ('left', 'right')
assert 0 < p.corner_radius <= min(wall, floor) and 0 < T < D-H

# Use the tested v1 construction frame until export. Installed v2 is
# rotated 180 degrees around the depth axis, so floor and roof swap.
# Local coordinates (x,d,u): d normal into housing from the plate back,
# u up the plate. World Y starts at the outer face's lower edge.
# Solve for the point where a roof descending at twice the tilt hits (D,R).
def residual(a):
    return H*math.cos(a) - (D-T*math.cos(a)-H*math.sin(a))*math.tan(2*a) - R


lo, hi = 0, math.pi/4 - 1e-6
assert residual(lo) > 0 > residual(hi)
for _ in range(60):
    mid = (lo+hi)/2
    if residual(mid) > 0:
        lo = mid
    else:
        hi = mid
a = (lo+hi)/2
c, s = math.cos(a), math.sin(a)
origin = T*c
pose = [[1, 0, 0, 0], [0, c, s, origin], [0, -s, c, 0]]
stop = Solid.cube([W+2, D+1, H+2]).translate([-1, -1, -1])


def ring(d, inset, radius):
    # Rounded corners in planes parallel to the face.
    return [(x+radius*math.cos(t), d, u+radius*math.sin(t))
            for i, (x, u) in enumerate([(W-radius, H-inset-radius),
                                        (radius, H-inset-radius),
                                        (radius, inset+radius),
                                        (W-radius, inset+radius)])
            for t in np.linspace(i*math.pi/2, (i+1)*math.pi/2, 17)]


def cylinder(x, u, start, end, r):
    return Solid.cylinder(end-start, r, circular_segments=64).rotate(
        [-90, 0, 0]).translate([x, start, u])


# In local section the floor and roof converge equally at +/-tan(a).
end = (D-origin)/c + 0.1
assert H-2*end*s/c > max(2*p.corner_radius, (wall+floor)/c)
outer = Solid.hull_points(ring(0, 0, p.corner_radius) +
                          ring(end, end*s/c, p.corner_radius))
inside = Solid.hull_points([(x, d, u) for d in (-1, end)
                            for x in (wall, W-wall)
                            for u in ((floor+d*s)/c, H-(wall+d*s)/c)])
back_stop = stop.translate([0, -wall, 0])
shell = (outer.transform(pose) ^ stop) - (inside.transform(pose) ^ back_stop)
plate = Solid.hull_points(ring(-T, 0, p.corner_radius) + ring(0, 0, p.corner_radius))
e = p.mounting_hole_edge_offset
holes = [(x, u) for u in (e, H-e) for x in (e, W-e)]
b, length = p.boss_outer_diameter/2, p.boss_depth
# Default to the physically tested clock insert interface.
fit = json.loads((ROOT.parent / 'crv-clock-insert' /
                  'parameters_amps_heatset_v4.json').read_text())
pilot = (p.insert_bore_diameter or fit['insert_pilot_diameter'])/2
depth = p.insert_bore_depth or fit['insert_pocket_depth']
lip, lead = fit['insert_lead_diameter']/2, fit['insert_lead_depth']
assert pilot < lip < b and lead < fit['insert_length'] < depth
assert b-fit['insert_outer_diameter']/2 >= 1.2
assert b-pilot >= 1.2 and length-depth >= 1.5
assert (e-pilot)*c-depth*s >= 1.5 and e > b
assert 0 < p.screw_length-T <= depth-0.5 and p.mounting_hole_diameter > 3
for x, u in holes:
    plate -= cylinder(x, u, -T-1, 1, p.mounting_hole_diameter/2)
    # Taper each pad back into the nearest side for rear-down printing.
    edge = wall/2 if x < W/2 else W-wall/2
    support = Solid.cube([0.5, length+11, 2*b]).translate([edge-.25, 0, u-b])
    pad = (cylinder(x, u, 0, length, b) + support).hull() ^ outer
    shell += pad.transform(pose)
    entry = Solid.cylinder(lead+.01, pilot, lip+.01, 64).rotate(
        [90, 0, 0]).translate([x, lead, u])
    shell -= (cylinder(x, u, -1, depth, pilot) + entry).transform(pose)
plate = plate.transform(pose)

r, bevel = p.cable_exit_diameter/2, p.chamfer
# Maximize Y by placing the chamfer as close to the original flat
# floor as allowed, then intersect the offset roof and rear limits.
margin = p.minimum_port_margin
assert margin >= 1
keep = r + bevel + margin
z = floor + keep
roof_limit = D - (wall + keep - (R-z)*math.cos(2*a))/math.sin(2*a)
y = math.floor(100*min(D-wall-keep, roof_limit))/100
installed_z = H*c-z
assert 0 < 2*bevel < wall and 2*r > p.loom_nominal_diameter
gaps = dict(top=z-floor, rear=D-wall-y,
            underside=(R-z)*math.cos(2*a)+(D-y)*math.sin(2*a)-wall,
            pads=(y-origin)*c-z*s-(length+11))
gaps = {k: v-r-bevel for k, v in gaps.items()}
assert min(gaps.values()) >= margin-1e-8, gaps


def port(start, finish, r1, r2):
    tool = Solid.cylinder(finish-start, r1, r2, 128).rotate([0, 90, 0])
    tool = tool.translate([start, y, z])
    return tool if p.cable_exit_side == 'right' else tool.mirror([1, 0, 0]).translate([W, 0, 0])


shell -= port(-1, wall+1, r, r)
shell -= port(-1, bevel, r+bevel+1, r)
shell -= port(wall-bevel, wall+1, r, r+bevel+1)


def clear(tool):
    assert (shell ^ tool).volume() < 1e-6


clear(plate)
clear(port(-1, wall+1, r-.01, r-.01))
for x, u in holes:
    clear(cylinder(x, u, -T, depth-.01, pilot-.01).transform(pose))
    clear(cylinder(x, u, 0, .01, lip-.02).transform(pose))
    plug = cylinder(x, u, depth+.01, length-.01, pilot).transform(pose)
    assert (plug-shell).volume() < 1e-6

# Optional five measured bounding boxes, including clips, terminals and bends.
boxes = p.switch_back_envelope_x_u_width_height_depth
if boxes is not None:
    assert len(boxes) == 5
    occupied = Solid()
    for x, u, w, h, d in boxes:
        assert min(w, h, d) > 0 and 0 <= x < x+w <= W and 0 <= u < u+h <= H
        part = Solid.cube([w, d, h]).translate([W-x-w, 0, H-u-h]).transform(pose)
        clear(part)
        assert (part ^ occupied).volume() < 1e-6 and (part-stop).volume() < 1e-6
        occupied += part

raw = shell.simplify(.0001).to_mesh64()
mesh = trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)
assert mesh.is_volume and len(shell.decompose()) == 1
rear = mesh.vertices[np.isclose(mesh.vertices[:, 1], D)]
assert abs(rear[:, 2].max()-R) < 1e-5
assert abs(plate.bounding_box()[1]) < 1e-6 and mesh.bounds[1, 1] <= D+1e-6
bottom = mesh.area_faces[mesh.face_normals[:, 2] < -.999999]
assert np.isclose(bottom.sum(), (W-2*p.corner_radius)*(D-origin))
def installed(obj):
    return obj.rotate([0, 180, 0]).translate([W, 0, H*c])


assembly = installed(shell)
assert abs(assembly.bounding_box()[2]) < 1e-6
mesh.apply_transform([[-1, 0, 0, W], [0, 1, 0, 0], [0, 0, -1, H*c], [0, 0, 0, 1]])
report = dict(plate_forward_tilt_deg=math.degrees(a), both_face_angles_deg=90-math.degrees(a),
              underside_rise_deg=2*math.degrees(a), vertical_face_span=H*c,
              lower_edge_setback=H*s, plate_front_upper_z=H*c-T*s, seat_upper_y=origin,
              rear_height=R, combined_depth=D, flat_top_area_mm2=bottom.sum(),
              holes_x_u=holes, insert_pilot=2*pilot, insert_depth=depth,
              entry_diameter=2*lip, entry_depth=lead, screw_engagement=p.screw_length-T,
              blind_floor=length-depth, port_clearances=gaps,
              installed_side=p.cable_exit_side, exit_y=y, exit_z=installed_z,
              throat_diameter=2*r, chamfer=bevel, rear_setback=D-y,
              v1_fit="passed per user",
              switch_boxes_checked=boxes is not None, physical_fit='pending',
              central_depth_by_u={u: min(((H-u)*c-floor)/s, (u*c-wall)/s,
                                         (D-wall-origin-(H-u)*s)/c)
                                  for u in range(5, int(H), 5)})
for orientation in ('assembly', 'print'):
    path = ROOT / f'base_v2_{orientation}.stl'
    if orientation == 'print':
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2, [1, 0, 0]))
        mesh.apply_translation(-mesh.bounds[0])
    mesh.export(path)
    check = trimesh.load(path)
    assert check.is_volume and check.is_watertight
    triangles = Mesh64(np.array(check.vertices), np.array(check.faces, dtype=np.uint64))
    assert len(Solid(triangles).decompose()) == 1
    report[path.name] = dict(bounds=check.bounds.tolist(), volume_mm3=check.volume,
                             watertight=True, connected_solids=1)
(ROOT / 'validation_v2.json').write_text(json.dumps(report, indent=2)+'\n')

# Draw real sections just behind the seat and through the middle of the shell.
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/nilight-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

ink, blue, teal = '#17324a', '#376485', '#00847b'
fig = plt.figure(figsize=(12, 7), facecolor='#f6f8fa')
fig.text(.05, .92, 'Nilight   /   Five-switch wedge', size=23, weight='bold', color=ink)
fig.text(.95, .925, 'REVISION   02     •     MILLIMETRES', ha='right', color=teal, weight='bold')
front = fig.add_axes([.05, .50, .90, .35])
side = fig.add_axes([.05, .05, .47, .36])
for ax in (front, side):
    ax.set_aspect('equal')
    ax.axis('off')


def draw_section(ax, section, color):
    for outline in section.to_polygons():
        x, y = outline.T
        positive = np.sum(x*np.roll(y, -1)-y*np.roll(x, -1)) > 0
        ax.add_patch(Polygon(outline, color=color if positive else 'white', lw=0))


front.set(xlim=(-2, W+2), ylim=(-1, H+1))
front.set_title(f'Plate seat    /    {W:g} × {H:g}    •    looking into the open housing',
                loc='left', color=ink, weight='bold', pad=12)
local = shell.translate([0, -origin, 0]).rotate([math.degrees(a)-90, 0, 0])
draw_section(front, local.slice(-.01).rotate(180).translate([W, H]), blue)
front.text(W/2, H/2, f'4 × {p.insert_thread}     /     {W-2*e:g} × {H-2*e:g} centres',
           ha='center', va='center', color=ink, size=15)
side.set(xlim=(-3, D+3), ylim=(-3, H+3))
side.invert_xaxis()
side.set_title('Centre section    /    front at right', loc='left', color=ink, weight='bold')
for obj, color in [(assembly, blue), (installed(plate), teal)]:
    draw_section(side, obj.transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).slice(W/2), color)
side.add_patch(Circle((y, installed_z), r, fill=False, ls='--', lw=2, color='#ca621e'))
side.text(y, installed_z, f'Ø{2*r:g}', ha='center', va='center', color='#ca621e')

fig.text(.56, .37, f'{D:g} deep   /   {R:g} rear height', color=ink, size=17, weight='bold')
fig.text(.56, .30, f'{math.degrees(a):.2f}° plate tilt   •   {math.degrees(a)*2:.2f}° underside rise', color=ink, size=13)
fig.text(.56, .23, f'Metal plate shown at {T:g} mm assumed thickness', color=teal, size=12)
fig.text(.56, .17, f'{p.cable_exit_side.title()} exit projected at Y {y:.2f}, Z {installed_z:.2f}', color='#ca621e', size=12)
fig.text(.56, .09, 'V1 fit passed   •   V2 loom fit pending', color=ink, size=12)
fig.savefig(ROOT / 'preview_v2.png', dpi=145)

# Slice through the straight portion of the port, viewed from its exterior.
fig, ax = plt.subplots(figsize=(9, 5), facecolor='#f6f8fa')
ax.axis('off')
ax.set_aspect('equal')
ax.set(xlim=(-D-10, 6), ylim=(-3, H+8))
ax.set_title('Installed left side    /    front at right', color=ink,
             loc='left', fontsize=16, weight='bold')
for obj, color in [(assembly, blue), (installed(plate), teal)]:
    view = obj.transform([[0, -1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, 0]])
    draw_section(ax, view.slice(-wall/2 if p.cable_exit_side == 'left' else -W+wall/2), color)
ax.add_patch(Circle((-y, installed_z), r+bevel, fill=False, color='#ffbb75', lw=2))
ax.text(-y, installed_z, f'Ø{2*r:g}', ha='center', va='center', color=ink, weight='bold')
for x in (-D, -y):
    ax.plot([x, x], [H*c, H+4], color=ink, lw=.9)
ax.annotate('', (-D, H+3), (-y, H+3), arrowprops=dict(arrowstyle='<->', color=ink))
ax.text(-(D+y)/2, H+4, f'{D-y:.2f} mm', color=ink, ha='center')
ax.text(-24, H*c-5, 'Flat top', ha='center', color='white', weight='bold')
ax.text(-41, 8, 'Sloped underside', color=ink, rotation=-math.degrees(2*a), ha='center')
fig.savefig(ROOT / 'left_v2.png', dpi=145, bbox_inches='tight')
