"""Interior fit-prototype mounts. Physical dimensions and allowances live in JSON.

Board seat_z is the underside of the bare PCB, measured from exterior floor Z=0.
The blue/green board envelopes are checking/preview solids, never printed parts.
"""
from manifold3d import Manifold


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0,y0,z0])


def cyl(r, h):
    return Manifold.cylinder(h, r, circular_segments=96)


def esp_seat(i):
    e = i["esp32"]
    assert e["orientation"] in ("usb_down", "usb_up")
    return e["seat_z"] if e["orientation"] == "usb_down" else e["future_usb_up_seat_z"]


def cradle(b, i, floor, edges):
    """Open under-board space, narrow edge ledges, and adhesive-friendly fences.

    Open connector edges avoid obstructing the USB and horizontal CAN headers.
    Edge copper/solder clearances are assumptions requiring a physical check.
    """
    x,y,l,w,z = b["x"],b["y"],b["size_x"],b["size_y"],b["seat_z"]
    a,c,t,h = i["cradle_edge_ledge"], i["cradle_edge_clearance"], i["cradle_wall_width"], i["cradle_lip_height"]
    m = Manifold()
    # End offsets keep the open connector ends unobstructed.
    dx0,dx1 = (.8 if "left" not in edges else -t), (.8 if "right" not in edges else -t)
    dy0,dy1 = (.8 if "front" not in edges else -t), (.8 if "rear" not in edges else -t)
    if "front" in edges:
        m += box(x+dx0,x+l-dx1,y-t,y+a,floor-.1,z)
        m += box(x+dx0,x+l-dx1,y-t,y-c,z-.1,z+h)
    if "rear" in edges:
        m += box(x+dx0,x+l-dx1,y+w-a,y+w+t,floor-.1,z)
        m += box(x+dx0,x+l-dx1,y+w+c,y+w+t,z-.1,z+h)
    if "left" in edges:
        m += box(x-t,x+a,y+dy0,y+w-dy1,floor-.1,z)
        m += box(x-t,x-c,y+dy0,y+w-dy1,z-.1,z+h)
    if "right" in edges:
        m += box(x+l-a,x+l+t,y+dy0,y+w-dy1,floor-.1,z)
        m += box(x+l+c,x+l+t,y+dy0,y+w-dy1,z-.1,z+h)
    return m


def gyro_mount(g, floor):
    x,y,l,w,z = g["x"],g["y"],g["size_x"],g["size_y"],g["seat_z"]
    d = g["hole_edge_offset"]
    m, holes = Manifold(), Manifold()
    for hx in [x+d,x+l-d]:
        m += cyl(g["post_diameter"]/2,z-floor+.1).translate([hx,y+d,floor-.1])
        holes += cyl(g["pilot_diameter"]/2,z-g["pilot_front_skin"]+.1).translate([hx,y+d,g["pilot_front_skin"]])
    # Equal-height pads support the opposite edge against rocking.
    for hx in [x+.6,x+l-3.0]:
        m += box(hx,hx+2.4,y+w-1.0,y+w,floor-.1,z)
    return m, holes


def tie_bridge(x,y,floor):
    m = box(x-4,x+4,y-2,y+2,floor-.1,floor+3.5)
    return m-box(x-5,x+5,y-.75,y+.75,floor+1,floor+2.5)


def make_interior(p):
    i,floor = p["interior"],p["wall"]
    e = dict(i["esp32"],seat_z=esp_seat(i))
    mounts = {
        "esp32": cradle(e,i,floor,["front","rear","right"]),
        "can": cradle(i["can"],i,floor,["left","right"]),
        "compass": cradle(i["compass"],i,floor,["front","rear","left","right"]),
    }
    mounts["gyro"], holes = gyro_mount(i["gyro"],floor)
    s = i["cable_saddle"]
    x,y,w,l,z,r = s["x"],s["y"],s["width"],s["length"],s["axis_z"],s["bundle_diameter_assumed"]/2
    saddle = box(x-w/2,x+w/2,y-l/2,y+l/2,floor-.1,z+1.5)
    groove = cyl(r,l+2).rotate([90,0,0]).translate([x,y+l/2+1,z])
    # Open the groove upward so wires can be laid in before applying a cable tie.
    saddle -= groove + box(x-r,x+r,y-l/2-1,y+l/2+1,z,z+3)
    # A tie passes horizontally beneath the cable; all retention stays on chassis.
    saddle -= box(x-w/2-1,x+w/2+1,y-1.25,y+1.25,z-r-3,z-r-1)
    mounts["cable_saddle"] = saddle
    for b in i["tie_bridges"]:
        mounts[b["name"]] = tie_bridge(b["x"],b["y"],floor)
    return mounts, holes


def component_envelopes(p):
    """Conservative illustrative volumes; unmeasured rear components are omitted.

    Header lengths and board sizes are user measurements; connector thickness,
    positions, button rear reach and cable size are explicit prototype allowances.
    """
    i,t = p["interior"],p["interior"]["pcb_thickness_assumed"]
    out = {}
    for name in ["esp32","can","compass","gyro"]:
        b = i[name]
        x,y,l,w = b["x"],b["y"],b["size_x"],b["size_y"]
        z = esp_seat(i) if name == "esp32" else b["seat_z"]
        board = box(x,x+l,y,y+w,z,z+t)
        if name == "gyro":
            for hx in [x+b["hole_edge_offset"],x+l-b["hole_edge_offset"]]:
                board -= cyl(b["hole_diameter"]/2,t+2).translate([hx,y+b["hole_edge_offset"],z-1])
        out[name+"_pcb"] = board
        if name == "can":
            out["can_terminal"] = box(x+.6,x+l-.6,y+w-7,y+w,z+t,z+b["total_height_allowance"])
            out["can_dupont"] = box(x+.6,x+l-.6,y-b["dupont_length"],y+2,z+2,z+7)
        elif name == "esp32":
            yc=y+w/2
            if b["orientation"] == "usb_down":
                usb0,usb1=z-(b["pcb_plus_usb"]-t),z
                out["esp32_connectors"] = box(x+1,x+l-1,y+.7,y+w-.7,z+t,z+t+b["connector_height_allowance"])
            else:
                usb0,usb1=z+t,z+b["pcb_plus_usb"]
                out["esp32_connectors"] = box(x+1,x+l-1,y+1,y+w-1,z-14,z)
            out["usb_socket"] = box(x-b["usb_overhang"],x+5,yc-4.5,yc+4.5,usb0,usb1)
            # Plug body/neck assumption: 12 mm wide, 7 mm tall at the socket axis.
            mid=(usb0+usb1)/2
            out["usb_plug"] = box(-p["width"]/2-8,x-b["usb_overhang"],yc-6,yc+6,mid-3.5,mid+3.5)
        else:
            # All sensor pins face up. Conservative box allows connectors anywhere
            # over the interior of the board, leaving mounting screw access separate.
            out[name+"_connectors"] = box(x+1,x+l-1,y+4,y+w-1,z+t,z+t+b["connector_height_allowance"])
    s=i["cable_saddle"]
    # Slight undersize avoids treating surface contact at the saddle as interference.
    out["can_cable"] = cyl(s["bundle_diameter_assumed"]/2-.05,15).rotate([90,0,0]).translate([s["x"],p["depth"]+3,s["axis_z"]])
    return out
