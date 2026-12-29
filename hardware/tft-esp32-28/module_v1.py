"""TFT_2_8_Integrated_ESP32, mm. Front view: right, down, toward viewer."""
from manifold3d import Manifold

PCB_W, PCB_H, PCB_T = 86.0, 50.0, 1.56
CORNER_RADIUS = None
GLASS_W, GLASS_H, RISE = 69.30, 50.0, 4.39
GLASS_X, GLASS_Y = (PCB_W - GLASS_W) / 2, 0.0
REAR_DEPTH = 4.0
HOLE_D = 4.0
PITCH_X, PITCH_Y = 77.0, 41.50
HOLES = [((PCB_W + sx * PITCH_X) / 2, (PCB_H + sy * PITCH_Y) / 2)
         for sy in (-1, 1) for sx in (-1, 1)]
MIC_X, MIC_Y, MIC_D = 4.5, 10.0, 2.0  # Y and acoustic diameter estimated
USB_Y = 25.0  # Right edge. Receptacle size, inset and Z unknown.


def cylinder(x, y, z, diameter, height):
    return Manifold.cylinder(height, diameter / 2, circular_segments=96).translate([x, y, z])


def glass_box(gap=0, height=RISE):
    return Manifold.cube([GLASS_W + 2 * gap, GLASS_H + 2 * gap, height]).translate(
        [GLASS_X - gap, GLASS_Y - gap, PCB_T])


def module():
    """Return separate solids so the conservative keepout never fills PCB holes."""
    pcb = Manifold.cube([PCB_W, PCB_H, PCB_T])
    for x, y in HOLES:
        pcb -= cylinder(x, y, -1, HOLE_D, PCB_T + 2)
    rear = Manifold.cube([PCB_W, PCB_H, REAR_DEPTH]).translate([0, 0, -REAR_DEPTH])
    return pcb, glass_box(), rear


def usb_plug_path(*, center_z, width, height, inset, reach, gap):
    """Right wall cutter sized from a project's plug body and insertion travel."""
    return Manifold.cube([inset + reach, width + 2 * gap, height + 2 * gap]).translate(
        [PCB_W - inset, USB_Y - width / 2 - gap, center_z - height / 2 - gap])
