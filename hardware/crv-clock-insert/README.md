# RD1 clock insert, AMPS heat-set revision 4

![CR-V clock insert fitted beside the hazard switch, with four brass heat-set inserts visible](clock_insert_installed.jpg)

The current insert uses four front-installed M3 heat-set inserts on the 38 × 30 mm AMPS pattern. The user identified Yaocom-Nuts-47 / ASIN B0DG59PW2R and confirmed 5 mm outside diameter and 4 mm length. Manufacturer installation-hole guidance is unknown. The model uses a 4.6 mm pilot diameter, now confirmed by the user’s successful insert fit.

## Print and fit the inserts

For a different printer, material or insert batch, use [heatset_fit_check_v4_print.stl](heatset_fit_check_v4_print.stl), one PETG strip, flat as supplied. Its three pockets are 4.4, 4.5 and 4.6 mm diameter in increasing order along the strip's X axis. Use the slicer's X axis to identify them. All use the modeled 5.2 mm depth and 7.2 mm boss diameter. Print with the same settings intended for the full insert, then assess flush seating, plastic distortion and retention with the actual inserts. The full insert uses the 4.6 mm diameter confirmed in the user’s print.

The full part is [dash_insert_amps_heatset_v4_print.stl](dash_insert_amps_heatset_v4_print.stl), one copy, front face down as supplied, 100% scale in millimeters. Inspect supports beneath the factory ears and bridging above the blind pockets. Install the inserts from the front until flush with the mounting face. The bosses are 7 mm deep, with 5.2 mm blind pockets, a short lead-in, and at least 1.8 mm of closed material behind each pocket.

The mating parts are [front revision 3 and base revision 4](../crv-tft-enclosure/README.md). Four M3 × 8 screws through the base's 3.3 mm wall enter the insert by 4.7 mm, engaging the 4 mm metal insert and leaving 0.5 mm to the pocket floor. Verify the actual screw length before tightening. For other AMPS accessories, select screw length from their wall thickness and this pocket depth.

## Files and verification

Run `python build_insert_amps_heatset_v4.py` with [requirements.txt](requirements.txt). [parameters_amps_heatset_v4.json](parameters_amps_heatset_v4.json) controls the pocket fit. The matching `_assembly.stl` uses the original clock reference coordinates, while `_print.stl` is oriented on the build plate. Earlier fit revisions remain in this directory.

[validation_amps_heatset_v4.json](validation_amps_heatset_v4.json) records watertightness, positive volume, connected-solid checks, modeled short-screw clearance, and closed pocket floors. The coupon export is also checked. The mating enclosure checks the connector passage and mounting at all five alignment settings. On **December 5, 2026**, the user reported that the threaded inserts “worked perfectly” and the clock insert “mounts perfectly in the car.” This confirms physical fit of the M3 inserts (5 mm OD × 4 mm long) and in-car mounting of AMPS heat-set revision 4. Quantified retention strength and long-term durability have not been tested; full TFT enclosure and connector-passage verification are separate. The generator preserves this dated user-reported evidence in the validation report.

This revision replaces the rear-nut attachment with front-installed threaded inserts. The earlier reported rear bolt/tab interference is retained in the historical record below. Long through-bolts are not the fastening method for this revision.

# Historical AMPS revision 3

Use [dash_insert_amps_v3_print.stl](dash_insert_amps_v3_print.stl) for the corrected insert, one copy at 100% scale in millimeters, front face on the bed as supplied. The mating enclosure is [front revision 3 / base revision 4](../crv-tft-enclosure/README.md). Inspect supports under the offset factory mounting ears and bridges over the nut channels in the slicer.

## Reported interference and correction

On November 30, 2026 the user reported that tabs obstruct bolts at two AMPS positions, using approximately 30 mm bolts. Revision 2 added its factory mounting ears after cutting the AMPS bores. Model inspection reproduced one 30 mm M3 shaft hitting the raised mounting tab at local AMPS coordinates U=19, V=-15. The second reported blockage has not yet been reproduced or identified.

Revision 3 cuts all four AMPS bores after completing the mounting tabs. This removes the obstructing material along the bolt path. The 38 × 30 mm pattern, front mating plane, nut pockets, and factory screw-hole centers and seating planes are retained. The raised tab gains a local clearance notch. A conservative geometric calculation leaves more than 2.1 mm between the affected bore and the factory screw hole. This is a clearance measurement, not a structural load test.

## Hardware and fit status

For the current TFT enclosure, use four M3 × 8 screws through its rear wall into four M3 nuts loaded through the insert's central opening. The four M3 × 30 screws belong to the separate front-to-base connection. See the [enclosure fastener list and assembly order](../crv-tft-enclosure/README.md#fasteners). The insert nut pockets accept nominal 5.5 mm across-flats, 2.4 mm thick M3 nuts. Longer accessory bolts require checking the actual assembled depth, head and driver access.

The builder reproduces the revision 2 shaft collision and checks all four 30 mm shaft envelopes against the revision 3 source solid and exported assembly STL. Nut-loading path, connected-solid, watertightness and positive-volume checks also run. These checks address shafts and the modeled nut-loading paths. The user's second obstruction and physical bolt-head/driver access remain pending confirmation. Revision 3 has not been printed or fitted to the vehicle.

## Current files

- [dash_insert_amps_v3_print.stl](dash_insert_amps_v3_print.stl) is the part to print.
- [dash_insert_amps_v3_assembly.stl](dash_insert_amps_v3_assembly.stl) uses the original reference assembly coordinates.
- [build_insert_amps_v3.py](build_insert_amps_v3.py) and [parameters_amps_v3.json](parameters_amps_v3.json) reproduce the revision.
- [validation_amps_v3.json](validation_amps_v3.json) records all four bolt checks and the reproduced earlier collision.
- [preview_amps_v3.png](preview_amps_v3.png) shows the part.

Install [requirements.txt](requirements.txt) in a Python environment and run `python build_insert_amps_v3.py`. The earlier revision 2 assembly STL is retained as the regression reference. The original measured source and attribution remain in the historical notes below.

# Historical AMPS revision 2

**Physical fit issue reported November 30, 2026.** The user reports that bolts at two of the four AMPS positions interfere with the factory mounting tabs, making the AMPS v2 insert unusable in the attempted assembly. A corrective revision is pending investigation of bolt direction, length and the contact locations. Earlier modeled-clearance results do not establish assembly clearance for the reported setup.

Use [dash_insert_amps_v2_print.stl](dash_insert_amps_v2_print.stl) for the current enclosure. The four front attachment points now use 38 × 30 mm AMPS spacing, 3.4 mm M3 screw clearance holes, and internal M3 nut pockets loaded from the open center. AMPS spacing supports other accessory mounts with compatible hardware. [AMPS dimensions](https://mountechusa.com/blogs/news/what-is-the-amps-mounting-pattern-hole-spacing-compatibility-how-to-use-it)

This revision requires a new print. The earlier insert was printed and compared favorably with the user's loose factory clock. In-car fit remains unverified. Revision 2 retains the modeled dash-fit body, front outline and factory rear mounting ears. Changes are localized to the front attachment pads, bores and nut-loading channels.

The earlier 38 × 24 mm insert has obstructed access for loose nuts behind some front pads. Its original nut-fastening instructions below are superseded by the internal pockets in revision 2.

## Printing and assembly

Print one at 100% scale in millimeters, front face on the bed as supplied. Inspect support needs beneath the offset rear mounting ears and bridging over the nut channels. This revision has passed geometry checks and has not been physically printed.

Slide four M3 hex nuts into the radial channels from the center opening. The channels guide each nut to its hole and restrain rotation. Nominal nuts are 5.5 mm across flats × 2.4 mm thick. Pockets are 5.8 mm across flats × 2.7 mm deep, behind a 2.1 mm front skin. Test the actual nuts before fitting the holder.

The matching TFT housing uses four M3 × 8 screws through its 3.3 mm rear wall. For other AMPS accessories, choose the screw length to engage the nut without bottoming against the pocket rear wall. The interface uses M3 hardware, so verify an accessory's hole and screw compatibility.

## Files and checks

- `build_insert_amps_v2.py` rebuilds this revision from primitives using `parameters_amps_v2.json`.
- `dash_insert_amps_v2_assembly.stl` is the same part in reference coordinates for CAD assembly.
- `validation_amps_v2.json` records mesh checks and tested nut insertion paths.
- `preview_amps_v2.png` shows the new insert.

Both exported STLs are reloaded and checked for watertightness and positive volume. The source is one connected solid. Nut insertion paths are checked against the modeled material. Physical hardware fit and strength require confirmation.

# Historical prototype v1 notes

New model built from primitives using dimensions measured from `car-clock.stl`, OLED CR-V Clock by zvakanaka, Thingiverse 4892250. The supplied download identifies its license as Creative Commons Attribution. Source attribution https://www.thingiverse.com/thing:4892250

The builder does not load or modify the original mesh. Dimensions are millimeters. Coordinates match the reference STL, with rear screw axes parallel to Z.

## Files

- `dash_insert_v1_print.stl` is the complete insert oriented face-down at Z=0. Print one at 100% scale. Inspect supports in your slicer, especially beneath the offset mounting ears. This orientation has not been sliced or physically tested.
- `dash_insert_v1_assembly.stl` is the same part in reference coordinates for designing the separate screen holder.
- `parameters.json` controls the face and front attachment interface.
- `build_insert.py` regenerates both meshes, the preview and validation report.

## Measured mounting geometry

Rear hole centers are (5, 55.5) and (53, 5), both 5.3 mm diameter. The first ear spans Z=-6 to -3.5, and the second spans Z=12 to 15. Their screw seating planes are deliberately offset. Overall width is 58 mm and length is 60.5 mm. The body uses a sampled side shoulder curve from the reference.

## New screen holder interface

Four 3.4 mm M3 clearance holes on a 38 × 24 mm rectangular pattern, normal to the front face. These are through holes for screws and separate nuts, with no threads or heat-set insert pockets. Select screw length when the holder thickness is known. Pads are 9 mm diameter and 5 mm thick. The nominal rounded opening is 38 × 26 mm, with the four pads projecting into its corners.

The front plane normal is approximately (0, 0.3609, 0.9326), at a distance of 35.22 mm from the reference origin. Its center is X=29, V=19.37 in the plane's local coordinates. The builder's `face` transform defines the mating interface precisely.

## Fit limitations

The front is a simplified planar rounded rectangle, 52 × 38 mm with 6 mm corner radii, fitted to the measured front envelope. The reference has a more complex curved surface. Ear outlines are simplified rectangular tabs. The shoulder curve is applied uniformly across the width. These approximations require a physical fit check for seating, clearance and screw access before designing the final holder. The STL is a prototype, and dash fit is unverified.

Both exported meshes are reloaded and checked for watertightness and positive volume. The source solid is also checked to be connected. No physical strength or printing validation has been performed.

## Regeneration

Install `requirements.txt` in a Python environment and run `python build_insert.py` from this directory.
