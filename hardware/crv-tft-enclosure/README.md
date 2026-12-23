# CR-V 2.8-inch TFT enclosure, base revision 4

![2.8-inch TFT enclosure mounted beside the CR-V hazard switch, displaying boost and RPM](tft_installed.jpg)

**Earlier physical fit issue reported November 30, 2026.** The user reports that bolts at two of the four AMPS positions interfere with the factory mounting tabs, making the AMPS v2 insert unusable in the attempted assembly. Insert revision 3 corrects one reproduced tab/shaft collision and checks all four 30 mm shaft paths. The second reported obstruction and physical head/driver access still need confirmation. The current heat-set revision uses front-installed threaded inserts and short screws. On **December 5, 2026**, the user confirmed that its threaded inserts worked perfectly and the clock insert mounts perfectly in the car. See the [clock insert validation record](../crv-clock-insert/README.md#files-and-verification).

The full enclosure uses the physically confirmed revision 2 face fit, recessed front screw heads, rear wiring and five horizontal mounting positions. It mates to the AMPS heat-set revision 4 clock insert. Overall size is 91 × 56 × 33.2 mm.

Base revision 4 enlarges the rear passage for the user-specified Deutsch DTM04-4P. It mates to front revision 3 and AMPS heat-set insert revision 4. Revision 3 was the first complete enclosure following the two face-fit tests. Filenames follow the repository convention of part, revision and orientation.

## Current print files

Print one of each in PETG at 100% scale in millimeters.

| Part | File | Supplied orientation |
| --- | --- | --- |
| Front bezel | [front_v3_print.stl](front_v3_print.stl) | Visible face on bed, PCB standoffs upward |
| Rear housing | [base_v4_print.stl](base_v4_print.stl) | Rear exterior on bed, cavity upward |
| AMPS clock insert | [dash_insert_amps_heatset_v4_print.stl](../crv-clock-insert/dash_insert_amps_heatset_v4_print.stl) | Front face on bed |

The face and housing are designed for printing in these orientations. Inspect the small bridges over screw recesses and nut pockets in the slicer. The clock insert retains its offset factory mounting ears, whose support needs should be checked as with the previous insert print. The heat-set revision 4 clock insert has user-confirmed insert fit and in-car mounting as of December 5, 2026. Full TFT enclosure verification remains pending.

The original prototype clock insert used 38 × 24 mm spacing. This assembly requires the new 38 × 30 mm AMPS insert, with four front-installed M3 threaded inserts.

## Confirmed screen interface

The user physically confirmed the revision 2 viewing opening, PCB holes and standoffs. The full enclosure retains the 60 × 46 mm opening, 3.4 mm through holes at the same four asymmetric positions, and 4.3 mm standoffs. The powered-on view is rotated 180 degrees from the original measurement drawings. In this view the mask covers 7 mm from the right glass edge and 2 mm from each other edge.

The glass retains 0.3 mm axial clearance. The bezel is thickened outward from 1.6 to 3.6 mm to accommodate cylindrical head recesses 6 mm diameter × 3.2 mm deep. This uses the recess style in the repository's round-gauge enclosure, sized for M3 heads. The 4.3 mm PCB-to-bezel spacing is preserved.

The rear housing supports the PCB around the same mounting holes and leaves 20.5 mm behind the PCB rear surface for wiring. The four long front screws close the housing and secure the PCB between its front and rear supports. The glass carries no clamping load in the nominal model.

## Horizontal positioning and wiring

Five complete four-hole sets provide 0, 5, 10, 15 or 20 mm rightward displacement relative to the clock insert center. Each set is 38 × 30 mm. Use four holes bearing the same offset in the [mounting guide](mounting_guide_v4.png). The numbers are diagram labels, not markings on the printed part.

The default assembly preview uses 20 mm rightward displacement. It places the housing's left edge 0.5 mm inside the clock insert face's left edge and extends 39.5 mm past its right edge toward the vent. The centered setting extends 19.5 mm left of the insert. Choose the setting that clears the actual hazard button and surrounding dashboard. The photograph establishes the clearance concern but does not provide measured hazard-button geometry.

The rear opening is now a 42 × 22 mm slot with 1 mm corner radii and 0.6 mm edge chamfers. Its width spans the 20 mm adjustment range, allowing a 22 × 22 mm connector-clearance profile to align with the insert opening at every setting. The whole slot need not be exposed through the insert; pass the connector through the portion aligned with the insert's center.

The design uses the user's DTM04-4P dimensions of 43.7 mm long × 19.6 mm wide × 19.2 mm high. The clearance profile provides 1.2 mm per side horizontally and 1.4 mm per side vertically. Feed the connector lengthwise through the empty housing and insert before fitting the PCB. The 43.7 mm connector body is too long to store straight within the 20.5 mm rear cavity. Any boot, latch or wire bundle extending beyond the supplied envelope still needs checking on the actual hardware. The unused white connector remains internal.

## Connector and electronics parts

The harness passage is sized for one Deutsch DTM04-4P receptacle using the dimensions supplied by the user. Supplier, boot, mating connector and contact part numbers are unknown. Connector pin assignments are not specified by this mechanical design. Electronics and wiring are documented in the [Touch Screen CAN BOM](../../touch-screen-can/docs/BOM.md) and [firmware guide](../../touch-screen-can/README.md).


## Fasteners

| Use | Quantity | Hardware |
| --- | --- | --- |
| Front face, PCB and housing | 4 | M3 × 30 screws with cylindrical heads up to 5.7 mm diameter and 3 mm high |
| Housing to AMPS insert | 4 | M3 × 8 screws, heads up to 5.7 mm diameter and 3 mm high |
| Rear housing pockets | 4 | M3 hex nuts, nominally 5.5 mm across flats and 2.4 mm thick |
| AMPS insert pockets | 4 | Yaocom M3 heat-set inserts, 5 mm OD × 4 mm long, Yaocom-Nuts-47 |
| Insert to factory fascia | 2 | Appropriate factory clock mounting screws |

Rear housing nut pockets are 5.8 mm across flats and 2.7 mm deep. Screw lengths assume the measured 1.5 mm PCB and exclude washers. Verify actual head dimensions and pocket fit. The M3 × 30 screws terminate nominally flush with the housing rear exterior. The M3 × 8 mounting screws enter the flush heat-set inserts by 4.7 mm through the base's 3.3 mm rear wall, with 0.5 mm clearance to the blind pocket floor. The 4.6 mm heat-set pilot diameter has user-confirmed fit as of December 5, 2026.

## Assembly

1. Verify the heat-set fit using the [insert test strip](../crv-clock-insert/README.md#print-and-fit-the-inserts), then install four inserts flush with the clock insert's front face.
2. Put four M3 nuts into the rear housing's corner pockets. Temporary tape can retain them while handling the housing.
3. Select one horizontal offset. Fasten the empty housing to the AMPS insert using its matching four-hole set and four M3 × 8 screws from inside the housing. This requires access before fitting the display.
4. Feed the DTM04-4P connector lengthwise through the aligned rear passage and insert while the housing is empty. Connect the header and arrange the wires within the cavity.
5. Seat the PCB on the four rear supports, checking that rear components clear the posts. Fit the front bezel with its wider mask on the powered-on screen's right.
6. Insert the four M3 × 30 screws through the front recesses and PCB holes into the rear captive nuts. Tighten evenly and lightly. Check the glass remains free of pressure and the case seam closes.
7. Fit the assembly to the removed dash fascia through the factory clock mounts. Verify hazard-button operation and surrounding clearance before completing installation.

Changing the horizontal setting later requires removing the bezel and PCB to reach the mounting screws.

## Verification

The builder checks each print, local assembly and vehicle-coordinate STL after export for watertightness and positive volume. Each printed part is a connected solid. Solid intersection checks cover the PCB, glass, connected header, white connector, housing seam, front screw heads and shafts, and rear nuts. The confirmed standoffs are compared against the actual revision 2 test STL within mesh precision.

All five mounting settings are checked for insert interference, the intended 8 mm mounting screws, driver access through the empty housing, and a 22 × 22 mm connector passage through the housing and insert. The supplied rectangular connector envelope is checked within that clearance profile. These checks do not establish rear bolt-head/driver access for other assembly methods. The heat-set insert builder checks the short mounting-screw paths and closed pocket floors.

The enlarged connector opening, full housing, recessed-head fit, nut-pocket fit and rear supports still need physical verification. The DTM passage checks are modeled, with no physical connector test yet. Positions of ordinary rear components beyond the supplied header and white connector footprints are unknown. Inspect their clearance around the four supports during assembly. The clock insert’s in-car mounting fit is user-confirmed as of December 5, 2026; clearance of the full screen housing at each horizontal setting remains unverified.

## Source and coordinate files

Run `python build_enclosure_v4.py` using the dependencies in `../crv-clock-insert/requirements.txt`. `parameters_v4.json` controls new enclosure choices. The builder reads `face_fit_v2_validation.json` for confirmed interface dimensions and `../crv-clock-insert/parameters_amps_heatset_v4.json` for the AMPS mount.

`front_v3_assembly.stl` and `base_v4_assembly.stl` files use original PCB measurement coordinates. `front_v3_vehicle.stl` and `base_v4_vehicle.stl` files place the screen in its corrected powered-on orientation, 20 mm rightward, in the clock insert's assembly coordinates. These are CAD duplicates of the print parts.

`build_face_fit.py` and `build_face_fit_v2.py` preserve the earlier tests. The user confirmed both, with the second test confirming the mask and standoffs. The old `build_enclosure.py` and generic `tray_*` / `bezel_*` files are the superseded draft with a top cable exit. Use the `front_v3_print.stl` and `base_v4_print.stl` files for the current assembly.
