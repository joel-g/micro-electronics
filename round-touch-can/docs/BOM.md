# Round Touch CAN — planned bill of materials

Planning baseline recorded 2026-11-30. Quantities are per instrument. This is a
proposed assembly, not a qualified production parts list. Exact purchasing and
revision details remain unknown where indicated.

| Item | Qty | Part / identifier | Purpose and compatibility |
| --- | --- | --- | --- |
| RTC-01 | 1 | [Waveshare ESP32-S3-Touch-LCD-1.85, documented SKU 28514](https://docs.waveshare.com/ESP32-S3-Touch-LCD-1.85) | Integrated ESP32-S3, 16 MB flash, 8 MB PSRAM, 360 × 360 ST77916 display, CST816 touch. Actual purchased PCB revision and supplier/order link unknown. Confirm touch variant; 1.85B/C are not substitutes without review. |
| RTC-02 | 1 | Waveshare 3.3 V CAN transceiver module, existing assembly type | Apparently SN65HVD230-based in the existing gauges; exact chip, module MPN/revision, supplier link, RS network, and termination remain unverified. Requires TXD/RXD logic interface compatible with 3.3 V. |
| RTC-03 | 0 or 1 | [Pololu D36V28F5, item 3782](https://www.pololu.com/product/3782) | Optional for direct vehicle power; omit with another suitable regulated USB supply. Fixed 5 V output, 5.3–50 V input, advertised typical maximum 3.2 A subject to input voltage and cooling. Same model identified by owner for the 2.8-inch screen; not yet verified with this round board. |
| RTC-04 | 1 set | Board-header interconnects and twisted CAN pair | UART-header 3V3/GND/GPIO43/GPIO44 to transceiver; CAN-H/CAN-L plus ground reference to ECU. Connector family, pitch, pin order, wire sizes, and exact assemblies to be verified. |
| RTC-05 | 1 | USB-C data/power cable | Programming and regulated 5 V power. Exact model unknown; CAN pin coexistence with USB data remains to be verified. |
| RTC-06 | 0 or 1 set | Fused switched-12 V input wiring and regulator-to-USB-C power lead | Required with RTC-03. Fuse, wire sizes, vehicle connector, protection components, and power-lead assembly remain to be selected. Use one power source at a time. |
| RTC-07 | 1 set, planned | Compact enclosure and mounting fasteners | CAD, dimensions, material, fastener sizes/quantities, and physical fit are not yet defined. Future models belong under the repository hardware directory. |

The integrated board supplies the display, touch controller, and processor.
Separate display modules, an ESP32 SuperMini, sensors, buttons, speaker,
microSD card, and system/RTC batteries are not required for the initial CAN
engine-gauge scope. No separate CAN decoder/controller module is needed: the
ESP32-S3 controller and shared firmware decode the stream through RTC-02.

Before ordering substitutes, verify the board variant, transceiver voltage and
interface, connector pinout, termination, and enclosure clearance. Regulator
ratings alone do not establish automotive transient qualification.

See the [project intent and status](../README.md),
[proposed wiring](../README.md#proposed-wiring),
[power options](../README.md#power-options),
[enclosure plan](../README.md#enclosure-plan), and
[verification plan](../README.md#verification-plan).
