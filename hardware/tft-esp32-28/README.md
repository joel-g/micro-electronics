# 2.8-inch TFT with integrated ESP32 — upright Fanatec mount

## V5 enclosure fit check

Hardware release `tft-esp32-28-v5.0.0` pairs **front v5 and base v5**.
Reuse the existing Fanatec arms. The [iRacing Dash firmware](../../iracing-dash/README.md)
has its own release version.

**Confirmed on hardware.** The user printed the v5 front and base, confirmed
the dash works and reported perfect alignment on their Fanatec wheelbase.

**USB-C cable fit.** Use the cable supplied with the display or a data cable
with a slim USB-C plug. Both fit the 11 × 7.85 mm opening. Some bulky plug
housings prevent the connector from seating fully.

After installing the inserts the user reported that the four internal
holders were too close together. V5 moves each boss, face post, bore and
head recess 0.5 mm outward on both axes. Centers are X = 4 and 82 mm,
Y = 3.75 and 46.25 mm from the PCB upper left. The 56 × 30 mm rear arm
mounts and the [Fanatec hardware](#fanatec-print-list-and-bom) are unchanged.

**For a different board revision**, check the pitch first. The tested 78 × 42.5 mm pitch differs from
the original 77 × 41.5 mm [module reference](module_v1.py). The diagonal
shift of 0.71 mm exceeds the 0.5 mm radial clearance of an M3 screw in
a 4 mm hole. A board matching the original drawing cannot accept four
straight M3 screws at the new centers.

| Qty | Part | Print at 100% in mm |
| --- | --- | --- |
| 1 | [PCB fit template v5](pcb_fit_v5_print.stl) | Optional for an unfamiliar board. Print flat, 1.6 mm thick. |
| 1 | [Front v5](front_v5_print.stl) | Visible face down, posts up. Check the bridges over the recesses. |
| 1 | [Base v5](base_v5_print.stl) | Rear down, cavity up. Inspect the four rear pilot openings. |

1. With the board unpowered, align the template outline with the PCB.
   Hold it parallel, clear of components. Check that four straight M3
   screws pass through the 3.2 mm gauge holes and PCB simultaneously
   without force or tilting. If they bind, check the actual hole centers
   before printing the pair or installing inserts.
2. Use front v5 and base v5 together. Dry-fit the PCB on all four supports.
   Check rear component clearance around the shifted 7.2 mm bosses. Fit
   the same eight M3 inserts with the electronics removed. Follow the
   [mount assembly steps](#fit-and-assembly) with the v5 screw details below.
3. Use four M3 × 12 mm screws with flat undersides and heads up to 5.7 mm
   diameter and 2.5 mm tall for a recessed fit. The 3.70 mm face skin
   replaces 4.35 mm. The 6 mm diameter recess is now 2.55 mm deep. The
   original 3 mm tall heads project 0.45 mm. The seat position keeps
   4.5 mm screw penetration and 0.7 mm tip clearance.
4. Verify screen and plug fit. The window, 0.4 mm glass gap and USB-C
   notch match v3. The thinner bezel sits 0.65 mm behind the front of
   the short arms. The arm dimensions in the table below refer to v3/v4.

Run `python build_enclosure_v5.py` with the [CAD dependencies](../crv-clock-insert/requirements.txt).
The [builder](build_enclosure_v5.py) exports [front](front_v5_assembly.stl)
and [base](base_v5_assembly.stl) in the [module frame](#mechanical-reference)
using the same print transforms as v3. The [local checks](validation_v5.json)
cover the tested pattern, legacy interference, screw seats, glass, USB-C,
rear supports, unchanged rear interface and watertight meshes. The fit result
applies to the tested board. Its exact PCB revision remains unknown.

## Fanatec arm options for the released enclosure

Use **front v5 and base v5** with two matching arms. The earlier v3 front and v4 base also work as a pair. For the lowest setup
with shorter tips, print **two [short v4 arms](fanatec_arm_short_v4_print.stl)**. The arms use
the existing M3 and M6 hardware. Print both on their sides as supplied.

| Arm pair | Case bottom above M6 centers | Bezel position |
| --- | --- | --- |
| [Short v4](fanatec_arm_short_v4_print.stl) | 33–48 mm | Flush with leg fronts, 6 mm forward of the wheelbase face |
| [Short v3](fanatec_arm_short_v3_print.stl) | 33–53 mm | Flush with leg fronts, 6 mm forward of the wheelbase face |
| [Short v2](fanatec_arm_short_v2_print.stl) | 38–58 mm | Flush with leg fronts, 6 mm forward of the wheelbase face |
| [Original v1](fanatec_arm_v1_print.stl) | 58–78 mm | Flush with the wheelbase face |

V4 keeps V3’s lowest position and shortens the leg tip another 5 mm.
With the bolt at the top stop the tip now reaches 24 mm below its center.
The bottom stop moves up 5 mm to maintain 5.7 mm of plastic at the end.
This gives 15 mm of travel. Total length is 107.25 mm, down from 112.25 mm
on v3 and 117.25 mm on v2. Check the shaft before operating the wheel.
The v5 installation confirms alignment on the tested setup. Shaft clearance
across the entire adjustment range remains unverified.

![Slotted tips with bolts aligned at the top stop](preview_fanatec_v4.png)

![Short v2 and v3 at minimum height on the same simplified wheelbase](preview_fanatec_v3.png)

V3 lowers the case another 5 mm to use the clearance near the curved sides
of the wheelbase. Both the slot and leg tip moved together. Start 5 mm
above minimum for the same position as v2 at its lowest setting. Lower
both sides evenly and check beneath both shelves and the center of the
case before tightening. The v3 arms have not been physically tested.

[Original v1 and short v2 comparison](preview_fanatec_v2.png)

The user confirmed the 56 mm gauge fit and reported a 20 mm gap below the
original shelf at minimum height, putting the display in front of the monitor.
The v2 arm moves the whole slotted foot 20 mm closer to the case. At the
same slot position the tips reach exactly as far below the bolts as before.
The 4 mm triangular brace remains at the bend. At minimum height the v2
shelf nominally meets the wheelbase top. Start a little higher and check
for contact with the fins before tightening. Short v2 physical fit is pending.

## Hardware release v4.0.0

Tag `tft-esp32-28-v4.0.0` includes the shared module model, enclosure,
all four arm options and the earlier fit checks. The recommended set for
low mounting uses the v3 front, v4 base and two short v4 arms. The user
confirmed the standalone v3 enclosure with USB-C connected and the 56 mm
mounting gauge. At release, the short v4 arms and shaft clearance still
needed physical verification.

## Fanatec print list and BOM

Use the matched [v5 parts and front screws](#v5-enclosure-fit-check).

Print at 100% in millimeters. The small test piece is optional for a new wheelbase.

| Qty | Part | Orientation or specification |
| --- | --- | --- |
| 1 | [Fanatec fit check v1](fanatec_fit_v1_print.stl) | Flat as supplied. Tests the two accessory holes before committing to the arms. Remove after testing. |
| 1 | [Front v5](front_v5_print.stl) | Visible face down, posts up |
| 1 | [Base v5](base_v5_print.stl) | Flat rear down, cavity up. Inspect bridges over the four downward-facing pilot holes. |
| 2 | Matching [Fanatec arms](#fanatec-arm-options-for-the-released-enclosure) | On the broad side as supplied. No mirroring. Inspect horizontal bores and slots for sag. |
| 1 | Integrated ESP32 TFT and USB-C cable | Use the supplied cable or a slim USB-C data plug. Bulky plugs may not fit. |
| 8 | Yaocom-Nuts-47 M3 inserts | 5 mm OD × 4 mm. Four inside and four from the rear. |
| 4 | M3 × 12 mm socket head screws | Front to internal inserts, heads up to Ø5.7 × 2.5 mm for recessed fit |
| 4 | M3 × 10 mm socket head screws | Arms to rear inserts through 5.5 mm plates, heads up to Ø5.7 × 3 mm, no washers |
| 2 each | M6 bolts and flat washers | Washer OD 12–14 mm. Length equals 6 mm leg plus washer thickness plus permissible accessory thread engagement. Confirm blind depth on your base before selecting length. |

## Fit and assembly

1. With the wheelbase off, line up the test piece with the **upper inner**
   accessory holes. Place the connecting bar above the holes. Check that
   both pads sit flat and both M6 bolts start freely by hand. Leave the
   housing screws alone. Check that neither bolt bottoms out.
2. Test the arms against the base before installing the electronics. Confirm
   clearance around the upper fins, shaft and wheel at both height limits.
   The 6.6 mm slots provide 15 mm of travel on v4 and 20 mm on earlier arms. The table above gives the height
   range for each pair. The shelf turns back over the wheelbase.
3. With the case empty, install the four rear inserts flush on the 56 × 30 mm
   pattern. The added 5 mm rear thickness gives 7 mm total material with
   4.6 mm pilots, 5.2 mm depth and 1.8 mm closed floors. Install the four
   internal inserts and follow the [v5 display assembly steps](#v5-enclosure-fit-check).
4. Screw both short upper plates to the rear with M3 × 10 screws before
   mounting the dash. Nominal engagement is 4.5 mm with 0.7 mm tip clearance.
   Both long legs point down with the slots facing the driver. Use washers
   on the M6 bolts. Start at mid-travel, level and secure both sides.
5. Check sight line, cable routing, ventilation and wheel clearance through
   rotation before powering up. The fit piece checks spacing and seating only.
   Full travel, bolt depth, print strength and vibration remain unverified.

## Short v4 reproduction and checks

With the [CAD dependencies](../crv-clock-insert/requirements.txt), run
`python build_fanatec_v4.py` and `python preview_fanatec_v4.py` here.
The [builder](build_fanatec_v4.py) reuses the v3 upper arm and moves the
rounded lower end up by 5 mm. Load the [v4 assembly arm](fanatec_arm_short_v4_assembly.stl)
in the same enclosure frame as v3 and duplicate at +56 mm X. Print orientation
is unchanged. The [checks](validation_fanatec_v4.json) cover the inherited
v3 geometry, end shape, slot sweep, screw access and watertight exports.
The [preview](preview_fanatec_v4.py) compares sections through the legs.

## Short v3 reproduction and checks

Run `python build_fanatec_v3.py` and `python preview_fanatec_v2.py --v3`
here with the [CAD dependencies](../crv-clock-insert/requirements.txt).
The [v3 builder](build_fanatec_v3.py) uses the v2 arm generator.
Load the [v3 arm](fanatec_arm_short_v3_assembly.stl) with the same enclosure
coordinates, +56 mm X duplication and print rotation as v2.

The [v3 checks](validation_fanatec_v3.json) assume the top is 26 mm above
the bolt centers under each arm and 31 mm between them. This approximates
the reported 5 mm extra room. With 4 × 4 mm bevel relief, the lowest
setting leaves 2 mm under the case center and zero nominal clearance
under the shelves. The exact curve, fins and shaft remain unmeasured.

## Short v2 reproduction and checks

With the [CAD dependencies](../crv-clock-insert/requirements.txt), run
`python build_fanatec_v2.py` and `python preview_fanatec_v2.py` here.
The [builder](build_fanatec_v2.py) uses v1 geometry. Load the [short arm](fanatec_arm_short_v2_assembly.stl)
in the same enclosure frame as v1, then duplicate it at +56 mm X. Print
orientation is the same as v1. The [comparison](preview_fanatec_v2.py)
aligns both assemblies to their wheelbase bolt axes.

[Local checks](validation_fanatec_v2.json) cover the slotted ends against v1,
screw paths, USB opening, bezel alignment, watertight exports and a simplified
wheelbase. The model infers a top 31 mm above the bolts from the reported
gap. It uses 4 × 4 mm of bevel relief for the brace. The user confirmed a
large bevel. The actual fins and rotating shaft are not modeled.

## Original arm reference and verification

[Original assembly preview](preview_fanatec_v1.png)

Measured from elknerps’ [Fanatec CSL DD IPhone holder](https://www.thingiverse.com/thing:6256484)
(`IphoneFanatec2.stl`, supplied under CC BY-SA). The two upper keyhole
arcs have centers at X = 100.065 and 155.935 mm, giving 55.87 mm pitch,
6.5 mm throat diameter and 6 mm plate thickness. This independent design
uses 56 mm nominal pitch. No holder mesh is bundled. The exact wheelbase
model used for the fit check was not recorded.

With the [CAD dependencies](../crv-clock-insert/requirements.txt), run
`python build_fanatec_v1.py` then `python preview_fanatec_v1.py` here.
The [builder](build_fanatec_v1.py) uses the v3 solids. The [preview](preview_fanatec_v1.py)
shows sections with simplified hardware. Load [front](front_v3_assembly.stl),
[base](base_v4_assembly.stl) and [one arm](fanatec_arm_v1_assembly.stl) together.
Duplicate the arm at +56 mm X. The [fit gauge](fanatec_fit_v1_assembly.stl)
uses the lowest setting in place of both arms. For these right-handed STL
files, view from +Z with +X right and +Y up. The arms extend toward negative
Y. The enclosure mounting pattern is symmetric vertically. The print arm
rotates −90° about Y. The base and gauge retain assembly orientation. All
print files shift to zero minimum XYZ.

[Local checks](validation_fanatec_v1.json) cover the v3 interior, USB opening,
rear pilot floors, M3 fit, M6 shaft and tool travel, and a flat wheelbase
envelope extending 30 mm above the bolts. Actual accessory surfaces and
rotating parts are absent from the model.

## Standalone enclosure v3

Print the **v3 front and v3 base together**. Both outlines changed. The
90.5 × 54.5 × 19.2 mm case has 2 mm walls and a smooth 86.5 × 50.5 mm
cavity with no guides. This leaves 0.25 mm per edge around the 86 × 50 mm
board, down from 1 mm in v2. The user printed and tested both v3 parts and
confirmed a good fit with the USB-C cable plugged in. The Fanatec bracket
and its attachment points are outside this revision.

![Front, base and section through the right wall](preview_v3.png)

## V3 prints and parts

Print at 100% in mm. The two print STLs are already oriented.

| Qty | Part | Specification |
| --- | --- | --- |
| 1 | [Front v3](front_v3_print.stl) | Visible face down, posts up. Inspect the small bridges over the head recesses in the slicer. |
| 1 | [Base v3](base_v3_print.stl) | Flat rear down, insert pockets up. |
| 1 | [Integrated ESP32 TFT](#mechanical-reference) | 86 × 50 mm PCB with 77 × 41.5 mm hole pitch. Exact model, supplier and revision unknown. |
| 4 | M3 heat-set inserts | Yaocom-Nuts-47, ASIN B0DG59PW2R, 5 mm OD × 4 mm long |
| 4 | M3 × 12 mm socket head screws | Cylindrical heads up to 5.7 mm diameter × 3 mm tall, flat underside, no washers |
| 1 | USB-C data cable | Right edge at Y = 25 mm. Plug body and exact cable model unknown. |

Viewed with USB-C on the right, the 61.3 × 47 mm window sits 2.5 mm left
of glass center. The left edge moved 1 mm left and the right edge 4 mm left
to adjust the visible black margins. Glass overlap is 1.5 mm on the left,
6.5 mm on the right and 1.5 mm at the top and bottom. The four 6.2 mm
posts rise 4.79 mm from the PCB, leaving 0.4 mm between glass and lip.
The rim stops 0.1 mm short of the front so the posts can seat on the board.
The microphone remains covered.

## Assembly and fit checks

1. Dry-fit the unpowered board in the empty base, USB-C right. Inspect the
   **7.2 mm diameter area around each rear hole** for components and exposed
   conductors before using brass inserts. Stop if the board rocks or metal
   could contact a trace. The 6.5 mm cavity leaves 2.5 mm beyond the nominal
   4 mm rear envelope except at the four supports. Verify that the board
   drops in freely and that the glass clears both long walls. Do not force it.
2. Remove the electronics. Heat-set the inserts flush from the open side of
   the base and let them cool. The [confirmed insert geometry](../crv-clock-insert/README.md#print-and-fit-the-inserts)
   uses a 4.6 mm pilot, 5.2 mm blind depth and a 5.2 mm entry tapering over
   0.3 mm. Check for raised plastic or proud inserts before refitting the PCB.
3. Center the front and start all four screws through the 3.4 mm bores.
   Tighten lightly in a diagonal pattern. Verify that only the mounting
   areas carry load and the glass remains free. The 6 × 3.2 mm counterbores
   recess a 3 mm head by 0.2 mm. Nominal penetration is 4.5 mm with 0.7 mm
   to the pocket floor. Check actual screw lengths and head fit.
4. Fit the USB-C plug without forcing it. The base notch narrows 3.5 mm
   on each side and rises 1.5 mm at the rear. The front tab extends 3 mm
   into the notch with 0.25 mm clearance at each end. Including the 0.1 mm
   seam, the clear opening is 11 × 7.85 mm (Z = −4.5 to +3.35 mm).
   Check full cable seating, lateral movement and all four powered screen
   margins. The true pixel bounds and plug body dimensions remain unknown.

## Reproduce v3

With the [CAD dependencies](../crv-clock-insert/requirements.txt), run
`python build_enclosure_v3.py` then `python preview_v3.py` in this directory.
The [builder](build_enclosure_v3.py) reuses the v2 fasteners and v1 module.
The [preview](preview_v3.py) uses sections of the actual solids. Load the
[front](front_v3_assembly.stl) and [base](base_v3_assembly.stl) together in
the [module frame](#mechanical-reference). Print transforms match v2.

The [local validation](validation_v3.json) checks the PCB and glass at all
four limits of lateral movement, screw paths, unchanged fastener geometry,
nominal port and viewing openings, rear keepout outside the bosses, and
watertight single-solid exports. The physical fit record comes from the
user’s print test and applies to the cable tested.

## Earlier v2 enclosure

The user confirmed good overall fit of the 92 × 56 × 19.2 mm v2 enclosure,
then reported lateral play, uneven black margins and excess USB clearance.
The [v2 front](front_v2_print.stl) and [v2 base](base_v2_print.stl) remain
available as a pair with their [original preview](preview_v2.png).

## Reproduce v2

Use the [CAD dependencies](../crv-clock-insert/requirements.txt) and run
`python build_enclosure_v2.py` then `python preview_v2.py` here. The
[generator](build_enclosure_v2.py) reads the [v4 insert parameters](../crv-clock-insert/parameters_amps_heatset_v4.json)
and shares the v1 module and export helper. The [preview](preview_v2.py)
shows CAD slices with illustrative installed hardware in section.

Load [front](front_v2_assembly.stl) and [base](base_v2_assembly.stl) in the
[module frame](#mechanical-reference) without auto-centering. The front print
rotates 180° about X, the base retains assembly orientation, and each print
moves to zero minimum XYZ. The [local validation](validation_v2.json) checks
single solids, watertight STL reloads, positive volume, part interference,
glass gap, rear clearance outside the bosses, screw paths, bearing surfaces,
pilot floors and the nominal USB cutout. These checks do not verify actual
component positions, insert retention or cable fit.

## Earlier v1 face coupon

Print **one [face_fit_v1_print.stl](face_fit_v1_print.stl)** at 100% in mm.
Put the smooth front on the bed with the four posts pointing up. No supports
are expected. The user confirmed a good physical fit on the integrated board.
The [standalone CR-V display](../crv-tft-enclosure/README.md) uses different holes.

![Front view with dashed post outlines and section through the upper holes](face_fit_v1_preview.png)

### V1 parts and fit check

| Qty | Item | Specification |
| --- | --- | --- |
| 1 | Integrated ESP32 TFT | 86 × 50 × 1.56 mm PCB, 77 × 41.5 mm hole pitch. Manufacturer, supplier, model and revision unknown. |
| 1 | Printed face v1 | 92 × 56 × 4.6 mm including posts |
| 4 | Suggested temporary screws | M3 × 10 mm nylon, flat underside, head diameter up to 6 mm |
| 4 | Matching nylon nuts | Up to 3 mm thick, subject to rear clearance |

1. With power disconnected, orient USB-C right and the microphone upper left.
   Lower the face straight over the glass. Check the microphone body clears
   the face and upper-left post. All four posts should sit flat without rocking.
2. Center the glass in the 70.1 × 50.8 mm opening. Check for a gap on every
   side. The nominal gap is 0.4 mm per edge. The 2 mm face and 2.6 mm posts
   put the glass 0.21 mm below the front. There is no lip over the glass.
3. Check that all four screws slide freely through the 3.4 mm bores and
   4 mm PCB holes together. The holes allow some movement. Keep the glass
   centered and never use the screws to pull a tight fit into place.
4. Inspect both sides of each mounting position. Only fit nuts if they bear
   on clear PCB and the screw ends clear components. The nominal grip is
   6.16 mm before nuts. Tighten lightly by hand in diagonally opposite pairs.
   Stop if the PCB flexes or any glass edge touches the print.
5. Try the intended USB-C cable and record plug clearance, post seating,
   hole alignment and the smallest glass gap. The back and sides remain open
   for wiring. No active display mask or vehicle mount is included.

## Mechanical reference

[Module source](module_v1.py) defines the board independently of print
allowances. Import [module_v1_assembly.stl](module_v1_assembly.stl),
[rear_keepout_v1_assembly.stl](rear_keepout_v1_assembly.stl) and
[face_fit_v1_assembly.stl](face_fit_v1_assembly.stl) together without
auto-centering. These are CAD references. The rear block reserves the entire
PCB footprint from Z = −4 to 0 because individual components are unmapped.
Allow additional room for connectors and cable bends in future housings.

All assembly coordinates use the upper-left rear PCB corner as origin,
X right, Y down, Z toward the viewer. In a right-handed CAD viewer looking
from +Z with +X right, +Y appears up. The diagram uses the supplied front
view. The print file rotates the coupon 180° about X and shifts its minimum
corner to zero. The PCB front is Z = 1.56. Glass spans X = 8.35–77.65,
Y = 0–50 and Z = 1.56–5.95, giving 9.95 mm overall including the rear block.

PCB corners are conservatively square. USB-C is at Y = 25 on the right.
The optional plug path helper takes project-specific plug dimensions, Z,
inset, reach and clearance. Receptacle size and placement in Z are unknown.
The microphone opening is disabled by default. Its X is 4.5, estimated Y is
10 and estimated acoustic diameter is 2 mm. Neither component body is modeled.
Active pixel bounds remain unknown.

## V1 rebuild and verification

With the [CAD dependencies](../crv-clock-insert/requirements.txt) installed,
run these commands here. The [builder](build_face_fit_v1.py) contains print
allowances and the optional microphone switch. Keep v1 defaults for reproduction.

```sh
python build_face_fit_v1.py
python preview_v1.py
```

The [local validation report](face_fit_v1_validation.json) covers connected
solids, watertight STL reloads, positive volume, glass clearance, PCB and rear
envelope interference, four M3 shaft paths and nominal bearing rings. The
[preview](preview_v1.py) is schematic. The v1 face fit is confirmed. The suggested fasteners
and USB-C plug clearance remain unverified. No firmware or wiring changes are required.
