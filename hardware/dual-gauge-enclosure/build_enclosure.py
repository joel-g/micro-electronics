"""Parametric CR-V dual-gauge fit prototype. All geometry is in millimeters.

Axes: X right, Y toward the back, Z up; front bottom center is the origin.
STLs use assembled coordinates, except cover_print.stl which is top-down.
Revision 7 trims the floor's leading edge flush to the tilted front for face-down printing.
"""
from pathlib import Path
import argparse
import json
import math
import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/dual-gauge-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from PIL import Image
import numpy as np
from manifold3d import CrossSection, Manifold, Error
import trimesh
from interior_mounts import make_interior, component_envelopes, esp_seat

ROOT = Path(__file__).resolve().parent
P = json.loads((ROOT / "parameters.json").read_text())
W, D, T = P["width"], P["depth"], P["wall"]
H = P["internal_height"] + 2 * T
G = P["seam_clearance"]
A = math.radians(P["face_tilt_deg"])
S, C, K = math.sin(A), math.cos(A), math.tan(A)
HALF = W / 2 - T - G
FACE_TOP = H - T - G
SEGMENTS = 160
PCB_R = P["display_pcb_diameter"] / 2
MOUNT_SPACING = P["display_mount_spacing"] + P["display_mount_spacing_adjustment"]
HOLE_DOWN = (P["display_overall_height"] - PCB_R - P["display_mount_from_bottom"]
             + P["display_mount_down_adjustment"])
POST_LENGTH = P["display_total_thickness"] - P["display_pcb_thickness"] + P["display_glass_gap"]
PCB_FRONT = T + POST_LENGTH


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def yz_prism(points, x0, x1):
    """Extrude a CCW YZ outline along positive X (a proper rotation)."""
    return CrossSection([points]).extrude(x1-x0).transform(
        [[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def cylinder(radius, height):
    return Manifold.cylinder(height, radius, circular_segments=SEGMENTS)


def face_bore(x, z, diameter):
    # Local circle lies in the tilted face plane, with axis normal to it.
    return cylinder(diameter/2, 20).translate([0, 0, -10]).transform(
        [[1, 0, 0, x], [0, S, -C, K*z], [0, C, S, z]])


def mesh(solid):
    m = solid.to_mesh()
    return trimesh.Trimesh(vertices=m.vert_properties[:, :3],
                           faces=m.tri_verts, process=True)


def display_transform(solid, cx):
    # Local X right, Y down the face, Z inward, with origin at aperture center.
    z = P["screen_center_height"]
    return solid.transform([[1, 0, 0, cx], [0, -S, C, K*z], [0, -C, -S, z]])


def guide_segment(angle):
    inside = PCB_R + P["display_guide_radial_clearance"]
    outside = inside + P["display_guide_wall"]
    half = P["display_guide_arc_deg"] / 2
    angles = np.radians(np.linspace(angle-half, angle+half, 25))
    outline = [[outside*math.cos(a), outside*math.sin(a)] for a in angles]
    outline += [[inside*math.cos(a), inside*math.sin(a)] for a in angles[::-1]]
    # Side guides span the entire PCB thickness, leaving the bottom tab open.
    return CrossSection([outline]).extrude(POST_LENGTH + P["display_pcb_thickness"] + .4).translate([0,0,T-.1])


def make_face(variant="pilot"):
    assert variant in ("pilot", "m2")
    face = yz_prism([[0, 0], [T/C, 0],
                     [K*FACE_TOP+T/C, FACE_TOP],
                     [K*FACE_TOP, FACE_TOP]], -HALF, HALF)
    for cx in [-P["screen_center_spacing"]/2, P["screen_center_spacing"]/2]:
        mounts = Manifold()
        for angle in [0, 180, 270]:
            mounts += guide_segment(angle)
        for hx in [-MOUNT_SPACING/2, MOUNT_SPACING/2]:
            post_dia = P["display_m2_post_diameter"] if variant == "m2" else P["display_post_diameter"]
            mounts += cylinder(post_dia/2, POST_LENGTH+.1).translate([hx, HOLE_DOWN, T-.1])
        face += display_transform(mounts, cx)
        for hx in [-MOUNT_SPACING/2, MOUNT_SPACING/2]:
            if variant == "pilot":
                bore = cylinder(P["display_pilot_diameter"]/2, PCB_FRONT-P["display_pilot_front_skin"]+.1).translate(
                    [hx, HOLE_DOWN, P["display_pilot_front_skin"]])
            else:
                bore = cylinder(P["display_m2_clearance_diameter"]/2, PCB_FRONT+2).translate([hx, HOLE_DOWN, -1])
                # Circular counterbore for the pictured cylindrical socket head.
                bore += cylinder(P["display_m2_head_recess_diameter"]/2,
                                 P["display_m2_head_recess_depth"]+1).translate([hx, HOLE_DOWN, -1])
            face -= display_transform(bore, cx)
        face -= face_bore(cx, P["screen_center_height"], P["screen_hole_diameter"])
    for x in [-P["button_center_x"], P["button_center_x"]]:
        face -= face_bore(x, P["button_center_height"], P["button_hole_diameter"])
    return face


def display_envelope(cx):
    """Measured PCB envelope plus conservative round display envelope.

    PCB round section and display are assumed concentric. The hidden tab-to-circle
    transition, display flat, components and header are not inferred from photos.
    """
    pcb = cylinder(PCB_R, P["display_pcb_thickness"])
    pcb += box(-P["display_tab_width"]/2, P["display_tab_width"]/2,
               0, P["display_overall_height"]-PCB_R, 0, P["display_pcb_thickness"])
    for hx in [-MOUNT_SPACING/2, MOUNT_SPACING/2]:
        pcb -= cylinder(P["display_mount_hole_diameter"]/2, 3).translate([hx, HOLE_DOWN, -.5])
    pcb = pcb.translate([0, 0, PCB_FRONT])
    glass_height = P["display_total_thickness"]-P["display_pcb_thickness"]
    glass = cylinder(PCB_R, glass_height).translate([0,0,T+P["display_glass_gap"]])
    return display_transform(pcb + glass, cx)


def make_base():
    """Same complete floor/mount geometry as the chassis, without its front face."""
    # Match the inclined face plane y=tan(A)*z. A square floor edge at y=0
    # protrudes 0.218 mm past it, lifting the whole face off the print bed.
    # Recess the floor solid 0.01 mm into the face to avoid coincident boolean
    # edges; the face fills this overlap in the complete L-shaped chassis.
    base = yz_prism([[.01, 0], [D-T-G, 0], [D-T-G, T], [K*T+.01, T]], -HALF, HALF)
    interior, mounting_holes = make_interior(P)
    for mount in interior.values():
        base += mount
    base -= mounting_holes
    for x,y in P["cover_screw_positions"]:
        base -= cylinder(P["cover_screw_clearance"]/2,T+2).translate([x,y,-1])
        base -= Manifold.cylinder(1.5,3.2,1.7,circular_segments=SEGMENTS).translate([x,y,0])
    return base


def make_parts(variant="m2"):
    chassis = make_base() + make_face(variant)

    outer = yz_prism([[0, 0], [D, 0], [D, H], [K*H, H]], -W/2, W/2)
    cover = outer - box(-W/2+T, W/2-T, -10, D-T, -1, H-T)

    # Bottom-open USB notch permits cover removal over a floor-mounted port.
    # Actual ESP32 support/port elevation awaits measurement of the board.
    uc, uw = P["usb_center_from_front"], P["usb_opening_width"]
    usb_top = P["usb_opening_top"] if P["interior"]["esp32"]["orientation"] == "usb_down" else esp_seat(P["interior"])+7
    cover -= box(-W/2-1, -W/2+T+1, uc-uw/2, uc+uw/2,
                 -1, usb_top)

    # Rear cable opening belongs to the removable cover, not the floor.
    rc, rw = P["rear_cable_center_x"], P["rear_cable_notch_width"]
    cover -= box(rc-rw/2,rc+rw/2,D-T-1,D+1,-1,P["rear_cable_notch_top"])

    for x, y in P["cover_screw_positions"]:
        boss = cylinder(P["cover_boss_radius"], P["cover_boss_height"]).translate(
            [x, y, T+G])
        # Clip the boss at the outer wall; merge into the cover side wall.
        boss = boss ^ box(-W/2, W/2, 0, D, 0, H)
        cover += boss
        cover -= cylinder(P["cover_screw_pilot"]/2,
                          P["cover_boss_height"]+2).translate([x, y, T+G-1])
    return chassis, cover


def export_face_down(chassis, variant):
    """Place the outward front face on Z=0, without raising it onto an edge."""
    angle = P["face_tilt_deg"]+90
    oriented = chassis.rotate([angle, 0, 0])
    m = mesh(oriented)
    # The face plane is already Z=0. Only center the footprint in X/Y;
    # translating the lowest vertex up would hide a protruding-edge defect.
    assert abs(m.bounds[0, 2]) < 1e-5, "Chassis protrudes past the front face"
    xy_center = (m.bounds[0, :2]+m.bounds[1, :2])/2
    offset = [-xy_center[0], -xy_center[1], 0]
    m.apply_translation(offset)
    name = f"chassis_v7_{variant}_face_down.stl"
    m.export(ROOT/name)
    loaded = trimesh.load_mesh(ROOT/name)
    assert loaded.is_watertight and loaded.is_winding_consistent
    assert abs(loaded.bounds[0, 2]) < 1e-5
    def bed_area(part):
        on_bed = np.all(np.abs(part.triangles[:, :, 2]) < 1e-5, axis=1)
        return float(part.area_faces[on_bed].sum())
    face_area = bed_area(mesh(make_face(variant).rotate([angle, 0, 0])))
    contact_area = bed_area(loaded)
    assert face_area > 1000 and abs(contact_area-face_area) < .05
    render_solids([(oriented, "#b6c6d3", offset)], "chassis_v7_face_down_preview.png")
    return {"file": name, "rotation_x_deg": angle, "watertight": True,
            "minimum_z_mm": float(loaded.bounds[0, 2]),
            "front_face_on_bed_area_mm2": round(contact_area, 2),
            "entire_planar_front_on_bed": True,
            "bounds_mm": loaded.bounds.tolist(),
            "limitation": "Geometry verified; not sliced. Internal overhangs may still need local supports."}


def validate(chassis, cover, variant="m2"):
    report = {"revision": 7, "variant": variant, "units": "mm", "assembled_envelope": [W, D, H],
              "clear_floor_to_roof": H-2*T, "parts": {}}
    for name, solid in [("chassis", chassis), ("cover", cover)]:
        m = mesh(solid)
        assert solid.status() == Error.NoError, (name, solid.status())
        assert len(solid.decompose()) == 1, f"{name}: disconnected pieces"
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
        output_name = f"chassis_v7_{variant}.stl" if name == "chassis" else "cover.stl"
        m.export(ROOT / output_name)
        if variant == "m2" and name == "chassis":
            m.export(ROOT / "chassis.stl")
        reloaded = trimesh.load_mesh(ROOT / output_name)
        assert reloaded.is_watertight and reloaded.is_winding_consistent
        report["parts"][name] = {"watertight": bool(reloaded.is_watertight),
            "connected_solids": len(solid.decompose()), "triangles": len(m.faces),
            "volume_mm3": round(m.volume, 2), "bounds_mm": m.bounds.tolist()}
    overlap = (chassis ^ cover).volume()
    assert overlap < 1e-5, f"Assembled interference: {overlap} mm^3"
    report["assembled_intersection_mm3"] = overlap
    # The cover must also clear the fixed chassis throughout upward removal.
    lifts = [0.1, 0.3, 1, 3, 5, 10, 20, 40, H]
    for dz in lifts:
        assert (chassis ^ cover.translate([0, 0, dz])).volume() < 1e-5
    report["verified_cover_lift_positions_mm"] = lifts
    report["display_mounts"] = {"hole_spacing_mm": MOUNT_SPACING,
        "original_measured_spacing_mm": P["display_mount_spacing"],
        "spacing_adjustment_total_mm": P["display_mount_spacing_adjustment"],
        "hole_offset_below_screen_center_mm": HOLE_DOWN, "post_length_mm": POST_LENGTH,
        "down_adjustment_along_face_mm": P["display_mount_down_adjustment"],
        "nominal_glass_gap_mm": P["display_glass_gap"],
        "guide_radial_clearance_mm": P["display_guide_radial_clearance"],
        "assumption": "Guides and recess sizes physically confirmed; hole centers corrected 0.75 mm down and spacing widened 0.35 mm total"}
    envelopes = [display_envelope(cx) for cx in [-P["screen_center_spacing"]/2, P["screen_center_spacing"]/2]]
    for env in envelopes:
        assert (chassis ^ env).volume() < 1e-5, "Display envelope intersects chassis"
        assert (cover ^ env).volume() < 1e-5, "Display envelope intersects cover"
        for dz in lifts:
            assert (cover.translate([0,0,dz]) ^ env).volume() < 1e-5
    assert (envelopes[0] ^ envelopes[1]).volume() < 1e-5
    report["display_mounts"]["modeled_envelope_clearances_passed"] = True
    if variant == "m2":
        assert P["display_m2_post_diameter"] > P["display_m2_head_recess_diameter"]
        assert PCB_FRONT-P["display_m2_head_recess_depth"] >= 2
        for cx in [-P["screen_center_spacing"]/2, P["screen_center_spacing"]/2]:
            for hx in [-MOUNT_SPACING/2, MOUNT_SPACING/2]:
                through = cylinder(P["display_m2_clearance_diameter"]/2-.01, PCB_FRONT+2).translate([hx,HOLE_DOWN,-1])
                head = cylinder(P["display_m2_head_recess_diameter"]/2-.01,
                                P["display_m2_head_recess_depth"]+.99).translate([hx,HOLE_DOWN,-1])
                assert (chassis ^ display_transform(through+head,cx)).volume() < 1e-5
                # Verify a continuous bearing surface under the socket head.
                seat = cylinder(1.85, .2)-cylinder(1.15, .2)
                seat = display_transform(seat.translate([hx, HOLE_DOWN, P["display_m2_head_recess_depth"]+.01]),cx)
                assert (seat-chassis).volume() < 1e-5
        report["m2_mounts"] = {"clearance_diameter_mm": P["display_m2_clearance_diameter"],
            "head_recess_diameter_mm": P["display_m2_head_recess_diameter"],
            "head_recess_depth_mm": P["display_m2_head_recess_depth"],
            "plastic_below_head_seat_mm": PCB_FRONT-P["display_m2_head_recess_depth"],
            "through_bores_and_bearing_surfaces_passed": True}
    for x in [-P["screen_center_spacing"]/2, P["screen_center_spacing"]/2]:
        assert (chassis ^ face_bore(x, P["screen_center_height"],
                                  P["screen_hole_diameter"]-0.02)).volume() < 1e-5
    assert P["screen_center_height"]-P["screen_hole_diameter"]/2*C-T >= 10
    assert H-2*T >= 50.8-1e-6 and D <= 63.5
    cp = mesh(cover.rotate([180, 0, 0]))
    cp.apply_translation([0, D, H])
    cp.export(ROOT / "cover_print.stl")
    cp.export(ROOT / "cover_v7_print.stl")
    mesh(cover).export(ROOT / "cover_v7.stl")
    report["interior"] = validate_interior(chassis, cover, lifts)
    # Both printable files sit on Z=0; chassis is already floor-down.
    assert abs(cp.bounds[0, 2]) < 1e-4
    # Front surface on bed, display posts/guides facing up. An extra 180-degree
    # turn relative to the original bare panel prevents resting on the mounts.
    trial_solid = make_face(variant)
    assert len(trial_solid.decompose()) == 1
    trial = mesh(trial_solid.rotate([P["face_tilt_deg"]+90, 0, 0]))
    trial.apply_translation(-trial.bounds[0])
    assert trial.is_watertight and trial.is_winding_consistent
    if variant == "m2":
        trial.export(ROOT / "face_fit_check.stl")
    trial.export(ROOT / f"face_mount_fit_check_v7_{variant}.stl")
    checked = trimesh.load_mesh(ROOT / f"face_mount_fit_check_v7_{variant}.stl")
    assert checked.is_watertight and checked.is_winding_consistent
    report["face_mount_fit_check"] = {"watertight": bool(checked.is_watertight),
        "bounds_mm": checked.bounds.tolist(), "orientation": "Front face down, mounts up"}
    report["face_down_print"] = export_face_down(chassis, variant)
    (ROOT / f"validation_v7_{variant}.json").write_text(json.dumps(report, indent=2)+"\n")
    if variant == "m2":
        (ROOT / "validation.json").write_text(json.dumps(report, indent=2)+"\n")
    return report


def validate_interior(chassis, cover, lifts):
    env = component_envelopes(P)
    for name in ["can", "compass", "gyro"]:
        assert P["interior"][name]["seat_z"]-T >= 1.5-1e-6
    report = {"esp32_orientation": P["interior"]["esp32"]["orientation"],
              "seat_heights_from_exterior_floor_mm": {name: (esp_seat(P["interior"]) if name == "esp32" else P["interior"][name]["seat_z"])
                    for name in ["esp32","can","compass","gyro"]},
              "clearance_above_inner_floor_mm": {name: P["interior"][name]["seat_z"]-T for name in ["can","compass","gyro"]},
              "gyro_blind_pilot_depth_mm": P["interior"]["gyro"]["seat_z"]-P["interior"]["gyro"]["pilot_front_skin"],
              "cover_fasteners_xy": P["cover_screw_positions"], "checked_envelopes": {}}
    displays = [display_envelope(cx) for cx in [-P["screen_center_spacing"]/2,P["screen_center_spacing"]/2]]
    # Placeholder button bodies: Ø12, 20 mm rearward projection. Screen headers
    # reserve the lower tab width and 14 mm of rearward connector length.
    buttons, headers = [], []
    for sign in [-1,1]:
        b = cylinder(6,20).transform([[1,0,0,sign*P["button_center_x"]],
              [0,-S,C,K*P["button_center_height"]+T/C],
              [0,-C,-S,P["button_center_height"]]])
        buttons.append(b)
        header = box(-11,11,22,25.5,PCB_FRONT+1.5,PCB_FRONT+15.5)
        headers.append(display_transform(header,sign*P["screen_center_spacing"]/2))
        assert (chassis ^ b).volume() < 1e-5, "Provisional button body hits chassis"
        assert (cover ^ b).volume() < 1e-5, "Provisional button body hits cover"
        assert (chassis ^ headers[-1]).volume() < 1e-5, "Provisional TFT header hits chassis"
    for name, part in env.items():
        overlap = (chassis ^ part).volume()
        assert overlap < 1e-5, f"{name} intersects chassis: {overlap:.4f} mm3"
        assert (cover ^ part).volume() < 1e-5, f"{name} intersects cover"
        for dz in lifts:
            assert (cover.translate([0,0,dz]) ^ part).volume() < 1e-5, f"Cover catches {name} at lift {dz}"
        for other in displays+buttons+headers:
            assert (other ^ part).volume() < 1e-5, f"{name} overlaps front hardware allowance"
        report["checked_envelopes"][name] = {"chassis_intersection_mm3": overlap}
    # Separate boards and their plugged-in connectors must clear each other.
    for a_name,a in env.items():
        for b_name,b in env.items():
            if a_name >= b_name or a_name.split('_')[0] == b_name.split('_')[0]:
                continue
            # USB belongs to ESP32, and cable meets the CAN terminal by design.
            if {a_name.split('_')[0],b_name.split('_')[0]} == {"usb","esp32"}:
                continue
            assert (a ^ b).volume() < 1e-5, f"Envelope collision: {a_name}, {b_name}"
    assert P["interior"]["compass"]["seat_z"] == P["interior"]["gyro"]["seat_z"]
    report["sensor_seats_coplanar"] = True
    report["gyro_hole_spacing_mm"] = P["interior"]["gyro"]["size_x"]-2*P["interior"]["gyro"]["hole_edge_offset"]
    report["limitations"] = "Seat heights are recorded above. PCB thickness, plug/body envelopes, cable size and sensor yaw remain provisional; revised mounts require a physical fit check."
    return report


def render_solids(parts, filename):
    """Orthographic triangle rasterizer with a depth buffer (no painter artifacts)."""
    size = (1400, 1000)
    elev, azim = math.radians(23), math.radians(-120)
    view = np.array([math.cos(elev)*math.cos(azim),
                     math.cos(elev)*math.sin(azim), math.sin(elev)])
    right = np.cross([0, 0, 1], view); right /= np.linalg.norm(right)
    up = np.cross(view, right)
    basis = np.stack([right, up, view], axis=1)
    projected, normals, colors = [], [], []
    for solid, color, offset in parts:
        m = mesh(solid)
        projected.append(((m.vertices+offset) @ basis)[m.faces])
        normals.append(m.face_normals)
        colors.append(np.tile(matplotlib.colors.to_rgb(color), (len(m.faces), 1)))
    triangles = np.concatenate(projected)
    normals = np.concatenate(normals)
    colors = np.concatenate(colors)
    low, high = triangles.min(axis=(0,1)), triangles.max(axis=(0,1))
    scale = min((size[0]-100)/(high[0]-low[0]), (size[1]-100)/(high[1]-low[1]))
    triangles[:, :, 0] = (triangles[:, :, 0]-(low[0]+high[0])/2)*scale + size[0]/2
    triangles[:, :, 1] = -(triangles[:, :, 1]-(low[1]+high[1])/2)*scale + size[1]/2
    light = np.array([-0.4, -0.6, 1]); light /= np.linalg.norm(light)
    colors *= np.clip(.70+.30*(normals @ light), .38, 1)[:, None]
    pixels = np.full((size[1], size[0], 3), [243,245,247], dtype=np.uint8)
    depth = np.full((size[1], size[0]), -np.inf)
    for tri, normal, color in zip(triangles, normals, colors):
        if normal @ view <= 1e-8:
            continue
        x0, y0 = np.maximum(np.floor(tri[:, :2].min(axis=0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(tri[:, :2].max(axis=0)).astype(int), np.array(size)-1)
        if x1 < x0 or y1 < y0:
            continue
        a, b, c = tri
        denom = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(denom) < 1e-9:
            continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]
        xx, yy = xx+.5, yy+.5
        u = ((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
        v = ((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom
        w = 1-u-v
        zz = u*a[2]+v*b[2]+w*c[2]
        old = depth[y0:y1+1, x0:x1+1]
        mask = (u >= -1e-7) & (v >= -1e-7) & (w >= -1e-7) & (zz > old)
        old[mask] = zz[mask]
        pixels[y0:y1+1, x0:x1+1][mask] = (color*255).astype(np.uint8)
    im = Image.fromarray(pixels).resize((700,500), Image.Resampling.LANCZOS)
    im.save(ROOT / filename)
    return im


def render(chassis, cover):
    fig = plt.figure(figsize=(15, 10), facecolor="#f3f5f7")
    fig.suptitle("DUAL GAUGE  /  DISPLAY MOUNTS · REVISION 7", x=.06, y=.97,
                 ha="left", fontsize=22, fontweight="bold", color="#182d3f")
    fig.text(.06, .925, f"{W:g} W × {D:g} D × {H:g} H mm  ·  5° recline  ·  50.8 mm clear internal height",
             fontsize=13, color="#526779")
    ax = fig.add_subplot(221)
    ax.imshow(render_solids([(cover, "#435a70", [0,0,0]),
                            (chassis, "#b6c6d3", [0,0,0])], "assembled.png"))
    ax.axis("off"); ax.set_title("ASSEMBLED · FRONT / LEFT", loc="left", fontsize=11)
    ax = fig.add_subplot(222)
    ax.imshow(render_solids([(cover, "#435a70", [0,0,36]),
                            (chassis, "#b6c6d3", [0,0,0])], "exploded.png"))
    ax.axis("off"); ax.set_title("COVER LIFTS OFF THE L-SHAPED CHASSIS", loc="left", fontsize=11)
    ax = fig.add_subplot(223, facecolor="#f3f5f7")
    ax.add_patch(Rectangle((-W/2, 0), W, H, fc="#435a70", ec="none"))
    ax.add_patch(Rectangle((-HALF, 0), 2*HALF, FACE_TOP, fc="#b6c6d3", ec="none"))
    for x in [-P["screen_center_spacing"]/2, P["screen_center_spacing"]/2]:
        ax.add_patch(Circle((x, P["screen_center_height"]), P["screen_hole_diameter"]/2,
                           fc="#f3f5f7", ec="#182d3f", lw=1))
        ax.text(x, P["screen_center_height"], "Ø33", ha="center", va="center", fontsize=12)
    for x in [-P["button_center_x"], P["button_center_x"]]:
        ax.add_patch(Circle((x, P["button_center_height"]), P["button_hole_diameter"]/2,
                           fc="#f3f5f7", ec="#182d3f", lw=1))
        ax.text(x, -6, "Ø7", ha="center", fontsize=10)
    ax.annotate("", (-W/2, H+7), (W/2, H+7), arrowprops={"arrowstyle":"<->", "color":"#526779"})
    ax.text(0, H+9, f"{W:g} mm", ha="center", fontsize=11)
    ax.set_aspect("equal"); ax.set_xlim(-W/2-5, W/2+5); ax.set_ylim(-12, H+18)
    ax.axis("off"); ax.set_title("FACE LAYOUT · SCHEMATIC", loc="left", fontsize=11)
    ax = fig.add_subplot(224, facecolor="#f3f5f7"); ax.axis("off")
    ax.text(0, .93, "FIT PROTOTYPE — CHECK BEFORE FINAL PRINT", fontsize=12,
            fontweight="bold", color="#182d3f", transform=ax.transAxes)
    notes = ["Two Ø7 mm front button holes, low and outboard",
             "Rear-left USB access: 14 mm wide, bottom-open",
             "2.5 mm walls; 0.3 mm seams",
             "Four underside screws retain the cover",
             "Ø33 mm openings confirmed by physical fit test",
             "Interior cradles, level sensor mounts, rear cable saddle"]
    for i, note in enumerate(notes):
        ax.text(0, .77-i*.12, note, fontsize=11, color="#526779", transform=ax.transAxes)
    fig.subplots_adjust(left=.06, right=.96, top=.86, bottom=.05, hspace=.15, wspace=.12)
    fig.savefig(ROOT / "preview.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    render_solids([(make_face("m2").rotate([0,0,180]), "#b6c6d3", [0,0,0])], "display_mounts.png")


def render_interior(chassis):
    rear = render_solids([(chassis.rotate([0,0,180]), "#acbdcb", [0,0,0])], "interior_chassis_v7.png")
    i=P["interior"]
    fig, axes = plt.subplots(1,2,figsize=(15,7),facecolor="#f3f5f7")
    ax=axes[0]
    ax.set_facecolor("#f3f5f7")
    ax.add_patch(Rectangle((-W/2,0),W,D,fc="#dce3e9",ec="#526779",lw=1))
    ax.add_patch(Rectangle((-HALF,0),2*HALF,5,fc="#8a9eae",ec="none"))
    colors={"esp32":"#83bfd0","can":"#dda15d","compass":"#8ab99b","gyro":"#b0a0d1"}
    labels={"esp32":"ESP32\nUSB down", "can":"CAN", "compass":"COMPASS", "gyro":"GYRO"}
    for name in ["esp32","can","compass","gyro"]:
        b=i[name]
        ax.add_patch(Rectangle((b["x"],b["y"]),b["size_x"],b["size_y"],fc=colors[name],ec="#526779",lw=1))
        z=esp_seat(i) if name=="esp32" else b["seat_z"]
        ax.text(b["x"]+b["size_x"]/2,b["y"]+b["size_y"]/2,labels[name],ha="center",va="center",fontsize=8,fontweight="bold",color="#182d3f",rotation=90 if name=="can" else 0)
    b=i["can"]
    ax.add_patch(Rectangle((b["x"]+.6,b["y"]-12),b["size_x"]-1.2,12,fc="#dda15d",ec="#9d6e3d",alpha=.3,hatch="//"))
    ax.text(b["x"]+b["size_x"]/2,b["y"]-6,"PINS",rotation=90,ha="center",va="center",fontsize=7)
    for x,y in P["cover_screw_positions"]:
        ax.add_patch(Circle((x,y),P["cover_boss_radius"],fc="#cad2da",ec="#687b8c"))
        ax.add_patch(Circle((x,y),1.7,fc="#f3f5f7",ec="#687b8c"))
    for b in i["tie_bridges"]:
        ax.add_patch(Rectangle((b["x"]-4,b["y"]-2),8,4,fc="#8a9eae",ec="#526779"))
    s=i["cable_saddle"]
    ax.add_patch(Rectangle((s["x"]-6,s["y"]-3),12,6,fc="#d9b28d",ec="#526779"))
    ax.annotate("CAN + reference ground",xy=(s["x"],58),xytext=(44,69),ha="center",fontsize=9,arrowprops={"arrowstyle":"->","color":"#526779"})
    ax.annotate("USB-C",xy=(-59.5,P["usb_center_from_front"]),xytext=(-69,28),ha="center",fontsize=9,arrowprops={"arrowstyle":"->","color":"#526779"})
    ax.annotate("Ground-wire\nretainer",xy=(7,53),xytext=(-1,64),ha="center",fontsize=8,arrowprops={"arrowstyle":"->","color":"#526779"})
    ax.text(0,-5,"FRONT / SCREENS",ha="center",fontsize=10,color="#526779")
    ax.set_xlim(-78,68);ax.set_ylim(-9,73);ax.set_aspect("equal");ax.axis("off")
    ax.set_title("TOP VIEW · COMPONENT POSITIONS",loc="left",fontsize=12,color="#182d3f")
    axes[1].imshow(rear);axes[1].axis("off")
    axes[1].set_title("PRINTED CHASSIS · VIEW FROM THE REAR",loc="left",fontsize=12,color="#182d3f")
    fig.suptitle("REVISION 7 · INTERIOR FIT PROTOTYPE",fontsize=21,color="#182d3f",x=.05,ha="left")
    fig.text(.05,.12,"ESP32 cradle: current USB-down board  |  Low CAN cradle  |  Coplanar sensor supports",fontsize=12,color="#526779")
    fig.text(.05,.07,"Rear cable notch is in the cover. Cable saddle and wire retainers stay on the floor.",fontsize=12,color="#526779")
    fig.text(.05,.025,"CAN and sensors: 1.5 mm underside clearance. ESP32 unchanged. Existing revision 5 cover fits.",fontsize=10,color="#526779")
    fig.tight_layout(rect=[.03,.16,.98,.92])
    fig.savefig(ROOT/"interior_preview_v7.png",dpi=160,facecolor=fig.get_facecolor())
    plt.close(fig)


def export_base_fit_check():
    base = make_base()
    assert base.status() == Error.NoError and len(base.decompose()) == 1
    m=mesh(base)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert abs(m.bounds[0,2]) < 1e-5
    m.export(ROOT/"base_v7_fit_check.stl")
    check=trimesh.load_mesh(ROOT/"base_v7_fit_check.stl")
    assert check.is_watertight and check.is_volume
    for name, envelope in component_envelopes(P).items():
        assert (base ^ envelope).volume() < 1e-5, f"Base conflicts with {name}"
    # All interior features use exactly the same generator as the full chassis.
    mounts,_ = make_interior(P)
    for name,mount in mounts.items():
        if name != "gyro":  # Gyro pilot bores intentionally remove post material.
            assert (mount-base).volume() < 1e-5, f"Missing base feature: {name}"
    report={"revision":7,"purpose":"Floor-only fit coupon; final chassis remains one L-shaped part",
            "watertight":bool(check.is_watertight),"connected_solids":1,
            "orientation":"Floor down, mounts up, Z=0", "bounds_mm":check.bounds.tolist(),
            "extents_mm":check.extents.tolist(),"volume_mm3":round(check.volume,2),
            "shared_geometry":"make_base() is used directly by make_parts()",
            "component_clearances_passed":True}
    (ROOT/"base_v7_validation.json").write_text(json.dumps(report,indent=2)+"\n")
    render_solids([(base.rotate([0,0,180]),"#acbdcb",[0,0,0])],"base_v7_preview.png")
    return report


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-only",action="store_true",help="Export just the floor fit coupon, its checks, and preview")
    args=parser.parse_args()
    if args.base_only:
        report=export_base_fit_check()
    else:
        chassis, cover = make_parts("m2")
        report = validate(chassis, cover, "m2")
        render(chassis, cover)
        render_interior(chassis)
        report["base_fit_check"]=export_base_fit_check()
    print(json.dumps(report, indent=2))
