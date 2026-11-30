"""Full TFT enclosure using the physically confirmed revision 2 face interface.
Geometry uses legacy PCB coordinates. Vehicle placement and previews rotate the
screen 180 degrees into the powered-on orientation. All distances are millimeters.
"""
from pathlib import Path
import hashlib
import json
import os

os.environ.setdefault('MPLCONFIGDIR', '/tmp/crv-mpl')
import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent
INSERT = ROOT.parent / 'crv-clock-insert'
FIT = json.loads((ROOT / 'face_fit_v2_validation.json').read_text())
MOUNT = json.loads((INSERT / 'parameters_amps_heatset_v4.json').read_text())
P = json.loads((ROOT / 'parameters_v4.json').read_text())
HOLES = FIT['hole_centers_legacy_coordinates_mm']
STANDOFF = FIT['standoff_height_mm']
FRONT = STANDOFF + P['face_thickness']
PCB_REAR = -P['pcb_thickness']
FLOOR_INNER = PCB_REAR - P['rear_clearance']
BACK = FLOOR_INNER - P['rear_wall']
CENTER = [42.5, 25]
# Corrected view reverses legacy X. Shift the mount toward legacy right to
# place the enclosure rightward in the vehicle.
MOUNT_CENTER_X = 42.5 + P['screen_offset_right']
CABLE_CENTER_X = 42.5 + (min(P['alignment_offsets_right']) + max(P['alignment_offsets_right']))/2


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def cylinder(x, y, z0, z1, radius, segments=64):
    return Manifold.cylinder(z1-z0, radius, circular_segments=segments).translate([x, y, z0])


def rounded(width, height, radius):
    return CrossSection.square([width-2*radius, height-2*radius], center=True).offset(radius, circular_segments=64)


def to_mesh(solid):
    raw = solid.simplify(.001).to_mesh64()
    return trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)


def checked_export(solid, name, face_down=False):
    assert len(solid.decompose()) == 1, name
    mesh = to_mesh(solid)
    assert mesh.is_watertight and mesh.is_volume, name
    mesh.export(ROOT / f'{name}_assembly.stl')
    printable = mesh.copy()
    if face_down:
        printable.apply_transform(np.diag([1, -1, -1, 1]))
    printable.apply_translation(-printable.bounds[0])
    printable.export(ROOT / f'{name}_print.stl')
    for suffix in ['assembly', 'print']:
        loaded = trimesh.load(ROOT / f'{name}_{suffix}.stl')
        assert loaded.is_watertight and loaded.is_volume, f'{name}_{suffix}'
    return {'watertight': True, 'connected_solids': 1, 'bounds_mm': mesh.bounds.tolist()}


# The front underside and PCB seating tips retain the validated test geometry.
outline = rounded(91, 56, 3).translate(CENTER)
face = outline.extrude(P['face_thickness']).translate([0, 0, STANDOFF])
face -= box(17, 77, 2, 48, STANDOFF-1, FRONT+1)
for x, y in HOLES:
    face += cylinder(x, y, 0, STANDOFF+.01, FIT['standoff_diameter_mm']/2)
    face -= cylinder(x, y, -1, FRONT+1, FIT['hole_diameter_mm']/2)
    face -= cylinder(x, y, FRONT-P['head_recess_depth'], FRONT+1, P['head_recess_diameter']/2)

# Tray reaches the bezel underside. Rear supports meet the PCB around its holes.
tray = outline.extrude(STANDOFF-BACK).translate([0, 0, BACK])
inside = rounded(91-2*P['side_wall'], 56-2*P['side_wall'], 1).translate(CENTER)
tray -= inside.extrude(STANDOFF-FLOOR_INNER+1).translate([0, 0, FLOOR_INNER])
for x, y in HOLES:
    tray += cylinder(x, y, FLOOR_INNER-.01, PCB_REAR, FIT['standoff_diameter_mm']/2)
    tray -= cylinder(x, y, BACK-1, 1, FIT['hole_diameter_mm']/2)
    tray -= cylinder(x, y, BACK-.01, BACK+P['nut_pocket_depth'], P['nut_across_flats']/np.sqrt(3), 6)

# Rear slot spans the five mounting positions. A connector passes through
# the portion aligned with the insert at the selected position.
port = rounded(P['cable_width'], P['cable_height'], P['cable_radius'])
tray -= port.extrude(P['rear_wall']+2).translate([CABLE_CENTER_X, 25, BACK-1])
flare = port.extrude(P['cable_chamfer'], scale_top=[1+2*P['cable_chamfer']/P['cable_width'], 1+2*P['cable_chamfer']/P['cable_height']])
tray -= flare.translate([CABLE_CENTER_X, 25, FLOOR_INNER-P['cable_chamfer']])
tray -= flare.rotate([180, 0, 0]).translate([CABLE_CENTER_X, 25, BACK+P['cable_chamfer']])
mount_holes = [(42.5+offset+u, 25+v) for offset in P['alignment_offsets_right'] for u in [-MOUNT['front_pitch_x']/2, MOUNT['front_pitch_x']/2] for v in [-MOUNT['front_pitch_y']/2, MOUNT['front_pitch_y']/2]]
for x, y in mount_holes:
    tray -= cylinder(x, y, BACK-1, FLOOR_INNER+1, MOUNT['front_hole_diameter']/2)

# Independent component envelopes, including clearance allowances from the handoff.
pcb = box(0, 85, 0, 50, PCB_REAR, 0)
for x, y in HOLES:
    pcb -= cylinder(x, y, PCB_REAR-1, 1, 1.75)
glass = box(10, 79, 0, 50, 0, 4)
glass_clearance = box(9.7, 79.3, -.3, 50.3, 0, 4)
header = box(.2, 3.8, 6.7, 43.3, PCB_REAR-15.3, PCB_REAR)
white = box(32, 58, 0, 18, PCB_REAR-3, PCB_REAR)
report = {}
for name, solid in [('front_v3', face), ('base_v4', tray)]:
    report[name] = checked_export(solid, name, face_down=name == 'front_v3')
for name, first, second in [
    ('face_glass_clearance', face, glass_clearance), ('face_pcb', face, pcb),
    ('tray_pcb', tray, pcb), ('tray_glass', tray, glass),
    ('tray_header', tray, header), ('tray_white_connector', tray, white),
    ('face_tray', face, tray),
]:
    overlap = abs((first ^ second).volume())
    assert overlap < 1e-6, (name, overlap)
    report[name+'_intersection_mm3'] = overlap

# Compare actual face solids below the original front surface, excluding recesses.
original_mesh = trimesh.load(ROOT / 'face_fit_v2_assembly.stl')
original = Manifold(Mesh64(original_mesh.vertices, np.asarray(original_mesh.faces, dtype=np.uint64)))
unchanged_zone = box(-4, 89, -4, 54, -.1, STANDOFF)
assert abs(((face- original) ^ unchanged_zone).volume()) < .001
assert abs(((original-face) ^ unchanged_zone).volume()) < .001
assert FRONT-P['head_recess_depth'] > STANDOFF
assert abs((FRONT-P['head_recess_depth']-P['pcb_screw_length']) - BACK) < 1e-6
head_seat = FRONT-P['head_recess_depth']
for x, y in HOLES:
    shaft = cylinder(x, y, head_seat-P['pcb_screw_length'], head_seat, 1.5)
    head = cylinder(x, y, head_seat, head_seat+3.0, 2.85)
    fastener = shaft + head
    nut = cylinder(x, y, BACK+.15, BACK+2.55, 5.5/np.sqrt(3), 6)
    nut -= cylinder(x, y, BACK-1, BACK+4, 1.5)
    assert abs((fastener ^ (face+tray+pcb+glass)).volume()) < 1e-5
    assert abs((nut ^ tray).volume()) < 1e-5
report['pcb_screw_and_nut_envelopes_clear'] = True
report['confirmed_standoffs_match_v2_mesh'] = True
report['viewing_opening_mm'] = FIT['viewing_opening_mm']
report['pcb_hole_centers_legacy_mm'] = HOLES
report['pcb_hole_diameter_mm'] = FIT['hole_diameter_mm']
report['glass_axial_clearance_mm'] = STANDOFF-4
report['rear_clearance_mm'] = P['rear_clearance']
report['head_recess_mm'] = [P['head_recess_diameter'], P['head_recess_depth']]
report['total_dimensions_mm'] = [91, 56, FRONT-BACK]
report['screen_offset_right_mm'] = P['screen_offset_right']
report['left_edge_inset_from_insert_face_mm'] = P['screen_offset_right'] - (91-MOUNT['face_width'])/2
report['right_overhang_from_insert_face_mm'] = P['screen_offset_right'] + (91-MOUNT['face_width'])/2

# Map the corrected powered-on view to the existing insert's face plane.
s, c = np.sin(np.radians(MOUNT['face_angle_deg'])), np.cos(np.radians(MOUNT['face_angle_deg']))
v, d = MOUNT['face_center_v'], MOUNT['face_plane_distance']
transform = np.array([[-1, 0, 0, 29+MOUNT_CENTER_X], [0, -c, s, c*(v+25)+s*(d-BACK)], [0, s, c, -s*(v+25)+c*(d-BACK)], [0, 0, 0, 1]])
for name, solid in [('front_v3', face), ('base_v4', tray)]:
    model = to_mesh(solid)
    model.apply_transform(transform)
    model.export(ROOT / f'{name}_vehicle.stl')
    loaded = trimesh.load(ROOT / f'{name}_vehicle.stl')
    assert loaded.is_watertight and loaded.is_volume
insert_mesh = trimesh.load(INSERT / 'dash_insert_amps_heatset_v4_assembly.stl')
insert = Manifold(Mesh64(insert_mesh.vertices, np.asarray(insert_mesh.faces, dtype=np.uint64)))
tray_vehicle = tray.transform(transform[:3].tolist())
insert_overlap = abs((tray_vehicle ^ insert).volume())
assert insert_overlap < .01
report['insert_contact_overlap_mm3'] = insert_overlap
# Check the rear passage and mount bolt access for every alignment setting.
connector_profile = CrossSection.square([P['connector_width'],P['connector_height']],center=True).extrude(P['connector_length'])
clearance_profile = rounded(22,22,P['cable_radius']).extrude(P['connector_length'])
assert abs((connector_profile-clearance_profile).volume()) < 1e-6
alignment_checks = []
for offset in P['alignment_offsets_right']:
    placement = transform.copy()
    placement[0, 3] = 29+42.5+offset
    connector_path = rounded(P['connector_clearance_profile'], P['connector_clearance_profile'], P['cable_radius']).extrude(80).translate([42.5+offset, 25, BACK-60])
    assert abs((connector_path ^ tray).volume()) < .001
    probe = connector_path.transform(placement[:3].tolist())
    assert abs((probe ^ insert).volume()) < .001
    overlap = abs((tray.transform(placement[:3].tolist()) ^ insert).volume())
    assert overlap < .01
    for u in [-MOUNT['front_pitch_x']/2, MOUNT['front_pitch_x']/2]:
        for v_offset in [-MOUNT['front_pitch_y']/2, MOUNT['front_pitch_y']/2]:
            x, y = 42.5+offset+u, 25+v_offset
            head = cylinder(x, y, FLOOR_INNER, FLOOR_INNER+3, 2.85)
            shaft = cylinder(x, y, FLOOR_INNER-8, FLOOR_INNER, 1.5)
            assert abs(((head+shaft) ^ (tray+pcb+header+white)).volume()) < 1e-5
            # The mounted screw reaches the side-loaded AMPS nut pocket.
            shaft_vehicle = shaft.transform(placement[:3].tolist())
            assert abs((shaft_vehicle ^ insert).volume()) < .001
            # Driver access before fitting the PCB.
            driver = cylinder(x, y, FLOOR_INNER, STANDOFF+1, 2.85)
            assert abs((driver ^ tray).volume()) < 1e-5
    alignment_checks.append({'offset_right_mm': offset, 'rear_port_clear': True,
        'insert_intersection_mm3': overlap,
        'left_overhang_mm': max(0, (91-MOUNT['face_width'])/2-offset)})
report['horizontal_alignment_settings'] = alignment_checks
report['connector_passage_clear_at_all_positions'] = True
report['connector_model'] = 'Deutsch DTM04-4P'
report['user_supplied_connector_dimensions_mm'] = [P['connector_length'], P['connector_width'], P['connector_height']]
report['connector_clearance_profile_mm'] = [22,22]
report['rear_slot_mm'] = [P['cable_width'],P['cable_height']]
report['pass_connector_before_installing_pcb'] = True
report['insert_sha256'] = hashlib.sha256((INSERT / 'dash_insert_amps_heatset_v4_assembly.stl').read_bytes()).hexdigest()
report['full_enclosure_physically_verified'] = False
(ROOT / 'validation_v4.json').write_text(json.dumps(report, indent=2)+'\n')

# Corrected powered-on orientation in previews. Use one triangle collection for
# proper occlusion between the PCB, glass and the printed parts.
fig = plt.figure(figsize=(14, 6))
for index, (title, explode) in enumerate([('Complete enclosure', False), ('Exploded enclosure', True)], 1):
    ax = fig.add_subplot(1, 2, index, projection='3d')
    triangles, colors = [], []
    for solid, color, shift in [(tray, '#667f8c', -12 if explode else 0), (pcb, '#2c806b', 0), (glass, '#142938', 0), (face, '#a5b8c2', 14 if explode else 0)]:
        model = to_mesh(solid)
        model.apply_transform(np.diag([-1, -1, 1, 1]))
        model.apply_translation([85, 50, shift])
        triangles.extend(model.triangles)
        colors.extend([to_rgba(color)]*len(model.faces))
    ax.add_collection3d(Poly3DCollection(triangles, facecolors=colors, shade=True))
    ax.set(xlim=(-7, 92), ylim=(-7, 57), zlim=(-40, 25), title=title, xlabel='X mm', ylabel='Y mm', zlabel='Z mm')
    ax.set_box_aspect((99, 64, 65))
    ax.view_init(48, -65)
fig.tight_layout()
fig.savefig(ROOT / 'preview_v4.png', dpi=170)
plt.close(fig)
# Rear-view hole guide. Horizontal X is legacy X because this is viewed from
# behind the powered-on screen; Y is inverted into its powered-on orientation.
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
ax = axes[0]
ax.add_patch(FancyBboxPatch((-3,-3),91,56,boxstyle='round,pad=0,rounding_size=3',facecolor='#d8e1e6',edgecolor='#344854'))
ax.add_patch(FancyBboxPatch((CABLE_CENTER_X-P['cable_width']/2,25-P['cable_height']/2),P['cable_width'],P['cable_height'],boxstyle='round,pad=0,rounding_size=1',facecolor='white',edgecolor='#344854'))
for offset in P['alignment_offsets_right']:
    for u in [-MOUNT['front_pitch_x']/2,MOUNT['front_pitch_x']/2]:
        x=42.5+offset+u
        for y in [25-MOUNT['front_pitch_y']/2,25+MOUNT['front_pitch_y']/2]:
            ax.add_patch(Circle((x,y),1.7,facecolor='#bf6b35' if offset==P['screen_offset_right'] else 'white',edgecolor='#344854'))
        ax.text(x,5,str(offset),ha='center',fontsize=9)
for x,y in HOLES:
    ax.add_patch(Circle((x,50-y),3.35,fill=False,edgecolor='#344854'))
ax.set(xlim=(-7,92),ylim=(58,-9),title='Rear view · matching numbers form each four-hole set')
ax.text(42.5,47,'Numbers = screen offset right (mm)',ha='center',fontsize=10)
ax.set_aspect('equal');ax.axis('off')
ax=axes[1]
offset=P['screen_offset_right']
ax.add_patch(FancyBboxPatch((offset-45.5,-28),91,56,boxstyle='round,pad=0,rounding_size=3',facecolor='#d8e1e6',edgecolor='#344854'))
ax.add_patch(FancyBboxPatch((-26,-19),52,38,boxstyle='round,pad=0,rounding_size=6',fill=False,linestyle='--',edgecolor='#b65e30',linewidth=2))
ax.add_patch(Rectangle((offset+8-42.5,-23),60,46,fill=False,edgecolor='#344854'))
ax.axvline(-26,color='#b65e30',linestyle=':')
ax.set(xlim=(-35,72),ylim=(37,-38),title='Front view · default 20 mm rightward setting')
ax.text(20,33,'Dashed outline = existing clock insert face',ha='center',fontsize=10)
ax.set_aspect('equal');ax.axis('off')
fig.tight_layout();fig.savefig(ROOT/'mounting_guide_v4.png',dpi=170);plt.close(fig)
print(json.dumps(report, indent=2))
