# Nilight five-switch dash enclosure, revision 2

This wedge holds a Nilight five-rocker switch panel on the CR-V dashboard
ledge between the [custom TFT display](../crv-tft-enclosure/README.md) and
the stereo. It encloses the terminals and routes seven leads out the left
side. The original metal faceplate doubles as the removable cover, so the
switches can be serviced from the front with the housing still attached.

![Original Nilight metal faceplate with five round rocker switches and four corner mounting holes](nilight_switch_plate.jpg)

**Print one [base_v2_print.stl](base_v2_print.stl)** at 100% in millimeters,
rear wall down. **Install flat side up** with the slope against the dash.
Keep the Nilight logo at the top as shown above. The green edge in the drawing is the metal
faceplate.

![Installed left side showing the 10 mm exit and sloped lower surface](left_v2.png)

## Revision 2 release

The revision 1 print passed its physical test fit. Turning it upside down
followed the dashboard contour better. Revision 2 keeps the tested wedge,
rim and M3 pattern. The exit changes physical walls so it stays on the
driver's left when facing the installed panel. Its diameter drops from
12 to 10 mm and its center moves 7.87 mm rearward.

The new hole center is **15.13 mm forward of the rear wall and 9.50 mm
below the flat top**. The builder moves it as far back as possible in
0.01 mm steps while keeping at least 1 mm clear of the inner top and
sloping underside, including the 0.5 mm chamfers on both lips.

![Front seat and center section in the new installed orientation](preview_v2.png)

## Parts and wiring

| Quantity | Item | Fit notes |
| --- | --- | --- |
| 1 | Printed base v2 | ASA or ABS, 4–5 perimeters |
| 1 | Existing Nilight panel with five switches | Measured 164.96 × 39.96, nominal 165 × 40 mm, exact model unknown |
| 4 | Yaocom M3 heat-set inserts, Yaocom-Nuts-47 | 5 mm OD × 4 mm long, matching the [CR-V clock insert v4](../crv-clock-insert/README.md) |
| 4 | M3 × 6 mm pan-head screws, provisional | Heads must span the Ø4 holes. Check length against actual plate thickness |
| 7 | Existing 22 AWG leads and terminals | Pinout and terminal part numbers unknown. Retain original circuit assignments |
| 1 length | 3/8 inch braided loom | Nominal Ø9.525 mm, check loaded diameter |
| As needed | 3M double-sided automotive mounting tape | Grade, thickness and dash compatibility unknown |

## Print and fit

1. Print with the narrow **rear wall on the bed** as exported. The front opens
   upward at an angle. Use a brim for stability. Inspect the exit, tapered boss
   supports and tilted pilot openings in the slicer for local support needs.
   Keep the plate seat, pilots and sloped underside free of support residue.
2. Compare the bare plate with the rim before installing inserts. Confirm the
   assumed **2 mm thickness and 2 mm corner radius**, hole positions and flush
   seating. Heat-set the inserts flush from the front, normal to the plate.
   The 8 mm bosses are 7 mm deep with 1.8 mm closed ends. A 6 mm screw through
   a 2 mm plate engages 4 mm with 1.2 mm to spare before bottoming.
3. With power disconnected, feed the loom through the left exit before
   fitting bulky connectors. The Ø10 throat gives only 0.475 mm nominal
   diameter clearance over the loom. Check the loaded braid in the printed
   opening before terminating the wires. Check the printed chamfers for roughness. Leave
   enough wire to pull the panel forward after undoing its four screws.
   Check all clips, insulated terminals and wire bends against the roof,
   floor and corner hardware. Confirm the plate seats without compressing wires.
4. Dry-fit below the [TFT enclosure](../crv-tft-enclosure/README.md) and above
   the stereo. Check display visibility, vent clearance, hazard button travel,
   switch operation, driver access and panel removal with tape thickness
   included. Only then tape the sloped underside per the tape instructions.

## Geometry and verification

[base_v2_assembly.stl](base_v2_assembly.stl) shows the installed orientation.
Facing the switches, X increases right from the left side, Y rearward from
the outer upper plate edge and Z upward from the lowest housing point.
The print file rotates −90° about X and shifts the minimum bounds to zero.
There is no surveyed vehicle frame.

The body and assumed plate span 65 mm in depth, excluding screw heads,
rockers and wiring. The rear is 12 mm high. The upper plate edge leans
forward 13.28° from vertical. The underside rises 26.56° toward the rear.
The flat top is 3 mm thick. Other walls are 2.5 mm. The four mounting
holes sit 6 mm from the edges on 153 × 28 mm centers.

**Switch depth varies across the opening.** Away from the bosses, measure
perpendicular to the rear of the plate. These limits include no fit allowance.

| Height along plate from bottom (mm) | 5 | 10 | 15 | 20 | 25 | 30 | 35 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Available depth (mm) | 10.3 | 31.5 | 52.7 | 57.5 | 50.5 | 29.3 | 8.1 |

[Local validation](validation_v2.json) checks both exported meshes for a
single watertight volume, plus modeled plate interference, rear height,
depth, flat top area, pilot clearance, closed ends and exit clearance.
Revision 2 still needs a physical print, loaded loom and installed fit check.
The [v1 print](base_v1_print.stl), [assembly](base_v1_assembly.stl),
[original drawing](preview_v1.png), [builder](build_enclosure_v1.py),
[parameters](parameters_v1.json) and [pre-print checks](validation_v1.json)
preserve the original test geometry and its earlier verification status.

## Regeneration

From this directory in a Python 3.13 virtual environment, run

```sh
python -m pip install -r ../crv-clock-insert/requirements.txt
python build_enclosure_v2.py
```

The [builder](build_enclosure_v2.py) reads [parameters](parameters_v2.json).
Null bore settings inherit the [tested v4 dimensions](../crv-clock-insert/parameters_amps_heatset_v4.json)
of Ø4.6 × 5.2 mm with a Ø5.2 × 0.3 mm lead-in. The plate and switch
measurements can be updated independently. To check five rectangular switch
envelopes, set `switch_back_envelope_x_u_width_height_depth` to five rows of
`[x, u, width, height, depth]` in mm. Use the lower left of each envelope
relative to the plate's lower left, with U measured up the tilted plate.
Include clips, connectors, wire bends and desired clearance. The builder
rejects intersecting boxes and housing collisions. Flexible routing and
the removal path still require a physical check.
